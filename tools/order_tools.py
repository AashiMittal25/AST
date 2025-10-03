import requests
from langchain_core.tools import tool
from models.cart_dto import CartItemDTO, CartSummaryResponse
from models.payment_dto import CreateOrderRequest, CreateOrderResponse
from utility.config import CART_SERVICE_URL, PAYMENT_SERVICE_URL

# -------------------------------
# CART SERVICE TOOLS
# -------------------------------
@tool
def add_to_cart(cart_item: CartItemDTO, jwt_token: str = "") -> CartItemDTO:
    """Add an item to the user's cart"""
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": cart_item.username} if jwt_token else {"X-User-Name": cart_item.username}
    response = requests.post(f"{CART_SERVICE_URL}/cart/add",
                             json=cart_item.dict(), headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@tool
def get_cart(username: str, jwt_token: str = "") -> list:
    """Get all items in the user's cart"""
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username} if jwt_token else {"X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}", headers=headers)
    response.raise_for_status()
    return [CartItemDTO(**item) for item in response.json()]

@tool
def remove_item_from_cart(username: str, product_id: int, jwt_token: str = "") -> dict:
    """Remove an item from the user's cart"""
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username} if jwt_token else {"X-User-Name": username}
    response = requests.delete(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Item removed successfully"}

@tool
def update_quantity(username: str, product_id: int, quantity: int, jwt_token: str = "") -> CartItemDTO:
    """Update the quantity of an item in the user's cart"""
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username} if jwt_token else {"X-User-Name": username}
    response = requests.put(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}/quantity",
                            json={"quantity": quantity}, headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@tool
def get_cart_summary(username: str, jwt_token: str = "") -> CartSummaryResponse:
    """Get a summary of the user's cart"""
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username} if jwt_token else {"X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}/summary", headers=headers)
    response.raise_for_status()
    return CartSummaryResponse(**response.json())

# -------------------------------
# PAYMENT SERVICE TOOLS
# -------------------------------

@tool
def proceed_to_pay(username: str, jwt_token: str = "") -> CreateOrderResponse:
    """Initiate the payment process for the user's cart"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.post(f"{PAYMENT_SERVICE_URL}/payments/create/{username}", headers=headers)
    response.raise_for_status()
    return CreateOrderResponse(**response.json())

@tool
def confirm_payment(order_id: str, username: str, jwt_token: str = "") -> dict:
    """Confirm the payment for an order"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.put(f"{PAYMENT_SERVICE_URL}/payments/confirmPayment/{order_id}/{username}", headers=headers)
    response.raise_for_status()
    return {"message": response.text}