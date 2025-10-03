from typing import Annotated, Optional, Literal
from typing_extensions import TypedDict
from langgraph.graph.message import AnyMessage, add_messages

def update_dialog_stack(left: list[str], right: Optional[str]) -> list[str]:
    """Push or pop the state."""
    if right is None:
        return left
    if right == "pop":
        return left[:-1]
    return left + [right]

class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    user_info: dict
    jwt_token: str
    dialog_state: Annotated[
        list[
            Literal[
                "assistant",
                "product",
                "order",
            ]
        ],
        update_dialog_stack,
    ]