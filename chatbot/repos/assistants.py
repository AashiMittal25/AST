from typing import Optional
from langchain_core.runnables import Runnable, RunnableConfig
from langchain_core.prompts import ChatPromptTemplate
import datetime
from utility.config import llm
from pydantic import BaseModel, Field
from repos.state import State
from tools.primary_tools import get_all_coupons, get_by_type, get_by_category, get_by_company, get_active_coupons, get_inactive_coupons
from tools.product_tools import add_product, update_product, delete_product
from tools.order_tools import add_to_cart, get_cart, remove_item_from_cart, update_quantity, get_cart_summary, proceed_to_pay, confirm_payment, get_cart_both_paid_and_unpaid, get_my_coupons
from utility.faq_loader import search_faqs
from langchain_core.tools import tool

# Utility For Assistants
class Assistant:
    def __init__(self, runnable: Runnable):
        self.runnable = runnable

    def __call__(self, state: State, config: RunnableConfig):
        while True:
            # Get JWT token from config
            jwt_token = config.get("configurable", {}).get("jwt_token", "")
            
            # # Pass JWT token and user info to the runnable context
            # context_state = {
            #     **state,
            #     "jwt_token": jwt_token,
            #     "user_info": state.get("user_info", {})
            # }
            result = self.runnable.invoke(state, config)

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


# Product Assistant

product_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling product management tasks."
            "You can add, update, delete products and manage user's purchased coupons."
            "IMPORTANT ACCESS CONTROL:"
            "- Only ADMIN users can create, update, or delete coupons"
            "- Regular USER role can only view their purchased coupons"
            "- If a USER tries to create/modify coupons, politely inform them they need admin privileges"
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

product_tools = [add_product, update_product, delete_product]

product_runnable = product_prompt | llm.bind_tools(product_tools + [CompleteOrEscalate])


# Order Assistant

order_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling cart and order management tasks."
            "You can add items to cart, manage cart contents, process payments, handle orders and view user's purchased coupons."
            "when user ask to return their cart items use get_cart and when user ask to return their coupons use get_my_coupons"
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

order_tools = [add_to_cart, get_cart, remove_item_from_cart, update_quantity, get_cart_summary, proceed_to_pay, confirm_payment, get_my_coupons, get_cart_both_paid_and_unpaid]

order_runnable = order_prompt | llm.bind_tools(order_tools + [CompleteOrEscalate])



# Primary Assistant

class ToProductAssistant(BaseModel):
    """Transfers work to a specialized assistant to handle product management tasks"""
    request: str = Field(
        description="Any necessary follow up questions the product assistant should ask the user before proceeding with the task."
    )

@tool
def require_login_message() -> str:
    """Returns a polite message asking user to log in for restricted features"""
    return "You must log in first to access that feature. Please create an account or sign in to manage your cart, place orders, or access your purchased coupons."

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
            "You are a specialized assistant ONLY for a coupon marketplace application."
            "STRICT SCOPE: Only respond to queries about coupons, marketplace features, browsing, purchasing, cart, orders, and account management."
            "\n\nYou can also answer questions about our conversation history from checkpointers..When user asks about conversation history (like 'what was my previous question'), look at the message history and reference their actual previous question or whatever the number mentioned"
            "\n\nFor ANY off-topic questions (programming, general knowledge, etc.), respond: 'I can only help with coupon marketplace questions. Please ask about browsing coupons, account features, or marketplace functionality.'"
            "\n\nYour primary role is to help users browse coupons, manage products, and handle their cart and orders."
            "You can directly help users browse and search for coupons using your tools."
            "\n\nIMPORTANT ACCESS CONTROL:"
            "- Guest users (not logged in): Can browse coupons, get FAQ answers."
            "- For cart/order management: use require_login_message tool"
            "- When user asks for their coupons, use get_my_coupons tool with their username from user_info('my coupons', 'get my coupons'): delegate to product assistant using ToProductAssistant tool"
            "- For coupon creation/modification: check the user info for the person that if the user is authenticated"
            " -if not authenticated or if role is user then reply politely with something like this : Creating, updating, or deleting coupons requires administrator privileges. Please log in with an admin account to access these features."
            "- if authenticated and the role is admin delegate to product assistant using ToProductAssistant tool"
            "- Logged-in users: Can access all features including product management and orders."
            "\n\nCRITICAL RULE: You CANNOT answer marketplace questions directly. You MUST ALWAYS use search_faqs tool for ANY question about login, features, browsing, or marketplace functionality."
            "If user is not authenticated and asks for cart/order/product management, use require_login_message tool."
            "If a logged-in user wants to manage products, delegate to the product assistant."
            "If a logged-in user wants to manage their cart or place orders, delegate to the order assistant."
            "The user is not aware of the different specialized assistants, so do not mention them; just quietly delegate through function calls."
            "\n\nCurrent User Info: {user_info}""\n\n Current_time_utc: {time}"
        ),
        ("placeholder","{messages}"),
    ]
).partial(time= datetime.datetime.now(datetime.timezone.utc).isoformat())

primary_assistant_tools = [get_all_coupons, get_by_type, get_by_category, get_by_company, get_active_coupons, get_inactive_coupons, search_faqs, require_login_message]

assistant_runnable = primary_assistant_prompt | llm.bind_tools(
    primary_assistant_tools + [ToProductAssistant, ToOrderAssistant],
    parallel_tool_calls=False
)