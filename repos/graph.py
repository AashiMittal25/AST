import os
from typing import Callable
from langchain_core.messages import ToolMessage
from repos.assistants import Assistant, CompleteOrEscalate, ToProductAssistant, ToOrderAssistant, product_runnable, order_runnable, product_tools, order_tools, assistant_runnable, primary_assistant_tools
from repos.state import State
from typing import Literal
from langgraph.checkpoint.mongodb import AsyncMongoDBSaver
from langgraph.graph import StateGraph, START,END
from langgraph.prebuilt import tools_condition
from langchain_core.messages import ToolMessage
from langchain_core.runnables import RunnableLambda
from langgraph.prebuilt import ToolNode
from utility.config import aclient
from tools.order_tools import set_jwt_token as set_order_jwt
from tools.product_tools import set_jwt_token as set_product_jwt
from langchain_core.runnables import RunnableLambda, RunnableConfig


def create_entry_node(assistant_name: str, new_dialog_state: str) -> Callable:
    def entry_node(state: State) -> dict:
        tool_call_id = state["messages"][-1].tool_calls[0]["id"]
        return {
            "messages": [
                ToolMessage(
                    content=f"The assistant is now the {assistant_name}. Reflect on the above conversation between the host assistant and the user."
                    f" The user's intent is unsatisfied. Use the provided tools to assist the user. Remember, you are {assistant_name},"
                    " and the product, order or any other action is not complete until after you have successfully invoked the appropriate tool."
                    " If the user changes their mind or needs help for other tasks, call the CompleteOrEscalate function to let the primary host assistant take control."
                    " Do not mention who you are - just act as the proxy for the assistant.",
                    tool_call_id=tool_call_id,
                )
            ],
            "dialog_state": new_dialog_state,
        }

    return entry_node


def handle_tool_error(state) -> dict:
    error = state.get("error")
    tool_calls = state["messages"][-1].tool_calls
    return {
        "messages": [
            ToolMessage(
                content=f"Error: {repr(error)}\n please fix your mistakes.",
                tool_call_id=tc["id"],
            )
            for tc in tool_calls
        ]
    }


def create_tool_node_with_fallback(tools: list) -> dict:
    def tool_node_with_jwt(state: State, config: RunnableConfig = None):
        # Get JWT token from config
        jwt_token = config.get("configurable", {}).get("jwt_token", "") if config else ""
        if jwt_token:
            set_order_jwt(jwt_token)
            set_product_jwt(jwt_token)
        # Execute the tool node
        tool_node = ToolNode(tools)
        return tool_node.invoke(state, config)
    
    return RunnableLambda(tool_node_with_jwt).with_fallbacks(
        [RunnableLambda(handle_tool_error)], exception_key="error"
    )

def pop_dialog_state(state: State) -> dict:
    """Pop the dialog stack and return to the main assistant.

    This lets the full graph explicitly track the dialog flow and delegate control
    to specific sub-graphs.
    """
    messages = []
    if state["messages"][-1].tool_calls:
        # Note: Doesn't currently handle the edge case where the llm performs parallel tool calls
        messages.append(
            ToolMessage(
                content="Resuming dialog with the host assistant. Please reflect on the past conversation and assist the user as needed.",
                tool_call_id=state["messages"][-1].tool_calls[0]["id"],
            )
        )
    return {
        "dialog_state": "pop",
        "messages": messages,
    }


# Graph Execution

builder = StateGraph(State)

def user_info(state: State):
    return {
        "user_info": state.get("user_info", {})
    }

builder.add_node("fetch_user_info", user_info)
builder.add_edge(START, "fetch_user_info")


# Product Assistant

builder.add_node("enter_product", create_entry_node("Product Assistant", "product"))
builder.add_node("product", Assistant(product_runnable))
builder.add_edge("enter_product","product")
builder.add_node("product_tools", create_tool_node_with_fallback(product_tools))

def route_product(state: State):
    route = tools_condition(state)
    if route ==END:
        return END
    tool_calls = state["messages"][-1].tool_calls
    did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
    if did_cancel:
        return "leave_skill"
    return "product_tools"

builder.add_edge("product_tools", "product")
builder.add_conditional_edges(
    "product",
    route_product,
    ["product_tools", "leave_skill", END]
)
builder.add_node("leave_skill", pop_dialog_state)
builder.add_edge("leave_skill", "primary_assistant")


# Order Assistant

builder.add_node("enter_order", create_entry_node("Order Assistant", "order"))
builder.add_node("order", Assistant(order_runnable))
builder.add_edge("enter_order","order")
builder.add_node("order_tools", create_tool_node_with_fallback(order_tools))

def route_order(state: State):
    route = tools_condition(state)
    if route ==END:
        return END
    tool_calls = state["messages"][-1].tool_calls
    did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
    if did_cancel:
        return "leave_skill"
    return "order_tools"

builder.add_edge("order_tools","order")
builder.add_conditional_edges(
    "order",
    route_order,
    ["order_tools","leave_skill",END]
)


# Primary Assistant
builder.add_node("primary_assistant", Assistant(assistant_runnable))
builder.add_node(
    "primary_assistant_tools", create_tool_node_with_fallback(primary_assistant_tools)
)

def route_primary_assistant(
    state: State,
):
    route = tools_condition(state)
    if route == END:
        return END
    tool_calls = state["messages"][-1].tool_calls
    if tool_calls:
        if tool_calls[0]["name"] == ToProductAssistant.__name__:
            return "enter_product"
        elif tool_calls[0]["name"] == ToOrderAssistant.__name__:
            return "enter_order"
        return "primary_assistant_tools"
    raise ValueError("Invalid route")

builder.add_conditional_edges(
    "primary_assistant",
    route_primary_assistant,
    ["primary_assistant_tools", "enter_product", "enter_order", END],
)
builder.add_edge("primary_assistant_tools","primary_assistant")


def route_to_workflow(
    state: State,
) -> Literal[
    "primary_assistant",
    "product",
    "order",
]:
    """If we are in a delegated state, route directly to the appropriate assistant."""
    dialog_state = state.get("dialog_state")
    if not dialog_state:
        return "primary_assistant"
    return dialog_state[-1]

builder.add_conditional_edges("fetch_user_info", route_to_workflow)



async_memory = AsyncMongoDBSaver(
    client=aclient,
    db_name="multiagent_checkpointer"
)
graph = builder.compile(checkpointer=async_memory)

# Graph visualization disabled for production
print("Multi-agent graph compiled successfully")

# Visualize the graph
try:
    png_bytes = graph.get_graph().draw_mermaid_png()
    with open('graph_structure.png', 'wb') as f:
        f.write(png_bytes)
    print('Graph saved to graph_structure.png')
except Exception as e:
    print(f"Graph visualization failed: {e}")

