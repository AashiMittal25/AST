import requests
from langchain.tools import Tool
from models.cart_dto import CartItemDTO, CartSummaryResponse
from models.payment_dto import CreateOrderRequest, CreateOrderResponse
from utility.config import CART_SERVICE_URL, PAYMENT_SERVICE_URL

# -------------------------------
# CART SERVICE TOOLS
# -------------------------------
@Tool(name="AddToCart", description="Add an item to the user's cart", return_direct=True)
def add_to_cart(cart_item: CartItemDTO, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}", 
               "X-User-Name": cart_item.username}
    response = requests.post(f"{CART_SERVICE_URL}/cart/add",
                             json=cart_item.dict(), headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@Tool(name="GetCart", description="Get all items in the user's cart", return_direct=True)
def get_cart(username: str, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}", 
               "X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}", headers=headers)
    response.raise_for_status()
    return [CartItemDTO(**item) for item in response.json()]

@Tool(name="RemoveItemFromCart", description="Remove an item from the user's cart", return_direct=True)
def remove_item_from_cart(username: str, product_id: int, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}", 
               "X-User-Name": username}
    response = requests.delete(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Item removed successfully"}

@Tool(name="UpdateItemQuantity", description="Update the quantity of an item in the user's cart", return_direct=True)
def update_quantity(username: str, product_id: int, quantity: int, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}", 
               "X-User-Name": username}
    response = requests.put(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}/quantity",
                            json={"quantity": quantity}, headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@Tool(name="GetCartSummary", description="Get a summary of the user's cart", return_direct=True)
def get_cart_summary(username: str, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}", 
               "X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}/summary", headers=headers)
    response.raise_for_status()
    return CartSummaryResponse(**response.json())

# -------------------------------
# PAYMENT SERVICE TOOLS
# -------------------------------

@Tool(name="ProceedToPay", description="Initiate the payment process for the user's cart", return_direct=True)
def proceed_to_pay(username: str, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}"}
    response = requests.post(f"{PAYMENT_SERVICE_URL}/payments/create/{username}", headers=headers)
    response.raise_for_status()
    return CreateOrderResponse(**response.json())

@Tool(name="ConfirmPayment", description="Confirm the payment for an order", return_direct=True)
def confirm_payment(order_id: str, username: str, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}"}
    response = requests.put(f"{PAYMENT_SERVICE_URL}/payments/confirmPayment/{order_id}/{username}", headers=headers)
    response.raise_for_status()
    return {"message": response.text}
