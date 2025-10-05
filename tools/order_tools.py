import requests
from langchain_core.tools import tool
from models.cart_dto import CartItemDTO, CartSummaryResponse
from models.payment_dto import CreateOrderRequest, CreateOrderResponse
from utility.config import CART_SERVICE_URL, PAYMENT_SERVICE_URL

# Global variable to store JWT token for tools
_jwt_token = ""

def set_jwt_token(token: str):
    """Set JWT token for tools to use"""
    global _jwt_token
    _jwt_token = token

# -------------------------------
# CART SERVICE TOOLS
# -------------------------------
@tool
def add_to_cart(cart_item: CartItemDTO) -> CartItemDTO:
    """Add an item to the user's cart"""
    headers = {"Authorization": f"Bearer {_jwt_token}", 
               "X-User-Name": cart_item.username} if _jwt_token else {"X-User-Name": cart_item.username}
    
    response = requests.post(f"{CART_SERVICE_URL}/cart/add",
                             json=cart_item.dict(), headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@tool
def get_cart(username: str) -> list:
    """Get all items in the user's cart"""
    headers = {"Authorization": f"Bearer {_jwt_token}", 
               "X-User-Name": username} if _jwt_token else {"X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}", headers=headers)
    response.raise_for_status()
    return [CartItemDTO(**item) for item in response.json()]

@tool
def remove_item_from_cart(username: str, product_id: int) -> dict:
    """Remove an item from the user's cart"""
    headers = {"Authorization": f"Bearer {_jwt_token}", 
               "X-User-Name": username} if _jwt_token else {"X-User-Name": username}
    response = requests.delete(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Item removed successfully"}

@tool
def update_quantity(username: str, product_id: int, quantity: int) -> CartItemDTO:
    """Update the quantity of an item in the user's cart"""
    headers = {"Authorization": f"Bearer {_jwt_token}", 
               "X-User-Name": username} if _jwt_token else {"X-User-Name": username}
    response = requests.put(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}/quantity",
                            json={"quantity": quantity}, headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@tool
def get_cart_summary(username: str) -> CartSummaryResponse:
    """Get a summary of the user's cart"""
    headers = {"Authorization": f"Bearer {_jwt_token}", 
               "X-User-Name": username} if _jwt_token else {"X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}/summary", headers=headers)
    response.raise_for_status()
    return CartSummaryResponse(**response.json())

# -------------------------------
# PAYMENT SERVICE TOOLS
# -------------------------------

@tool
def proceed_to_pay(username: str) -> CreateOrderResponse:
    """Initiate the payment process for the user's cart"""
    headers = {"Authorization": f"Bearer {_jwt_token}"} if _jwt_token else {}
    response = requests.post(f"{PAYMENT_SERVICE_URL}/payments/create/{username}", headers=headers)
    response.raise_for_status()
    return CreateOrderResponse(**response.json())

@tool
def confirm_payment(order_id: str, username: str) -> dict:
    """Confirm the payment for an order"""
    headers = {"Authorization": f"Bearer {_jwt_token}"} if _jwt_token else {}
    response = requests.put(f"{PAYMENT_SERVICE_URL}/payments/confirmPayment/{order_id}/{username}", headers=headers)
    response.raise_for_status()
    return {"message": response.text}