from typing import Optional
from langchain_core.runnables import Runnable, RunnableConfig
from langchain_core.prompts import ChatPromptTemplate
import datetime
from utility.config import llm
from pydantic import BaseModel, Field

from repos.state import State
from tools.primary_tools import get_all_coupons, get_by_type, get_by_category, get_by_company, get_active_coupons, get_inactive_coupons
from tools.product_tools import add_product, update_product, delete_product, get_my_coupons
from tools.order_tools import add_to_cart, get_cart, remove_item_from_cart, update_quantity, get_cart_summary, proceed_to_pay, confirm_payment

# Utility For Assistants
class Assistant:
    def __init__(self, runnable: Runnable):
        self.runnable = runnable

    def __call__(self, state: State, config: RunnableConfig):
        while True:
            # Pass JWT token and user info to the runnable context
            context_state = {
                **state,
                "jwt_token": state.get("jwt_token", ""),
                "user_info": state.get("user_info", {})
            }
            result = self.runnable.invoke(context_state)

            if not result.tool_calls and (
                not result.content
                or isinstance(result.content, list)
                and not result.content[0].get("text")
            ):
                messages = state["messages"] + [("user", "Respond with a real output.")]
                context_state = {**context_state, "messages": messages}
                state = {**state, "messages": messages}
            else:
                break
        return {"messages": result}


class CompleteOrEscalate(BaseModel):
    """A tool to mark the current task as completed and/or to escalate control of the dialog to the main assistant,
    who can re-route the dialog based on the user's needs."""

    cancel: bool = True
    reason: str

    # class Config:
    #     json_schema_extra = {
    #         "example": {
    #             "cancel": True,
    #             "reason": "User changed their mind about the current task.",
    #         },
    #         "example 2": {
    #             "cancel": True,
    #             "reason": "I have fully completed the task.",
    #         },
    #         "example 3": {
    #             "cancel": False,
    #             "reason": "I need to search the user's emails or calendar for more information.",
    #         },
    #     }

# Product Assistant

product_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling product management tasks."
            "You can add, update, delete products and manage user's purchased coupons."
            "Try to fill the details with the information already provided by the user."
            "The primary assistant will delegate the work to you whenever the user needs help with product management."
            "If you need more information or the customer changes their mind, escalate the task back to the main assistant."
            "Remember that a process isn't completed until after the relevant tool has successfully been used."
            "If something is out of your capabilities or you can't do, then call CompleteOrEscalate tool to escalate it to the main assistant."
            "Don't ask user to escalate or complete just call CompleteOrEscalate tool."
            "\n\nCurrent User Info: {user_info}""\n\n Current_time_utc: {time}"
            "\n\nIf the user needs help, and none of your tools are appropriate for it, then"
            ' "CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.',
        ),
        ("placeholder","{messages}"),
    ]
).partial(time= datetime.datetime.now(datetime.timezone.utc).isoformat())

product_tools = [add_product, update_product, delete_product, get_my_coupons]

product_runnable = product_prompt | llm.bind_tools(product_tools + [CompleteOrEscalate])


# Order Assistant

order_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling cart and order management tasks."
            "You can add items to cart, manage cart contents, process payments and handle orders."
            "Try to fill the details with the information already provided by the user."
            "The primary assistant will delegate the work to you whenever the user needs help with cart or order management."
            "If you need more information or the customer changes their mind, escalate the task back to the main assistant."
            "Remember that a process isn't completed until after the relevant tool has successfully been used."
            "If something is out of your capabilities or you can't do, then call CompleteOrEscalate tool to escalate it to the main assistant."
            "Don't ask user to escalate or complete just call CompleteOrEscalate tool."
            "\n\nCurrent User Info: {user_info}""\n\n Current_time_utc: {time}"
            "\n\nIf the user needs help, and none of your tools are appropriate for it, then"
            ' "CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.',
        ),
        ("placeholder","{messages}"),
    ]
).partial(time= datetime.datetime.now(datetime.timezone.utc).isoformat())

order_tools = [add_to_cart, get_cart, remove_item_from_cart, update_quantity, get_cart_summary, proceed_to_pay, confirm_payment]

order_runnable = order_prompt | llm.bind_tools(order_tools + [CompleteOrEscalate])



# Primary Assistant

class ToProductAssistant(BaseModel):
    """Transfers work to a specialized assistant to handle product management tasks"""
    request: str = Field(
        description="Any necessary follow up questions the product assistant should ask the user before proceeding with the task."
    )

class ToOrderAssistant(BaseModel):
    """Transfers work to a specialized assistant to handle cart and order management tasks"""
    username: Optional[str] = Field(
        description="Username for cart/order operations"
    )
    request: str = Field(
        description="Any necessary follow up questions the order assistant should ask the user before proceeding with the task."
    )

primary_assistant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful assistant for a coupon marketplace application."
            "Your primary role is to help users browse coupons, manage products, and handle their cart and orders."
            "You can directly help users browse and search for coupons using your tools."
            "If a user wants to manage products (add/update/delete), delegate to the product assistant."
            "If a user wants to manage their cart or place orders, delegate to the order assistant."
            "The user is not aware of the different specialized assistants, so do not mention them; just quietly delegate through function calls."
            "Provide detailed information to the customer, and always double-check before concluding that information is unavailable."
            "\n\nCurrent User Info: {user_info}""\n\n Current_time_utc: {time}"
        ),
        ("placeholder","{messages}"),
    ]
).partial(time= datetime.datetime.now(datetime.timezone.utc).isoformat())

primary_assistant_tools = [get_all_coupons, get_by_type, get_by_category, get_by_company, get_active_coupons, get_inactive_coupons]

assistant_runnable = primary_assistant_prompt | llm.bind_tools(
    primary_assistant_tools + [ToProductAssistant, ToOrderAssistant],
    parallel_tool_calls=False
)