import requests
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from models.cart_dto import CartItemDTO, CartSummaryResponse
from models.payment_dto import CreateOrderRequest, CreateOrderResponse
from utility.config import CART_SERVICE_URL, PAYMENT_SERVICE_URL

# -------------------------------
# CART SERVICE TOOLS
# -------------------------------
@tool
def add_to_cart(cart_item: CartItemDTO, config: RunnableConfig) -> CartItemDTO:
    """Add an item to the user's cart (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": cart_item.username}
    
    response = requests.post(f"{CART_SERVICE_URL}/cart/add",
                             json=cart_item.dict(), headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@tool
def get_cart_both_paid_and_unpaid(username: str, config: RunnableConfig) -> list:
    """Get all items in the user's cart (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}", headers=headers)
    response.raise_for_status()
    return [CartItemDTO(**item) for item in response.json()]

@tool
def remove_item_from_cart(username: str, product_id: int, config: RunnableConfig) -> dict:
    """Remove an item from the user's cart (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username}
    response = requests.delete(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Item removed successfully"}

@tool
def update_quantity(username: str, product_id: int, quantity: int, config: RunnableConfig) -> CartItemDTO:
    """Update the quantity of an item in the user's cart (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username}
    response = requests.put(f"{CART_SERVICE_URL}/cart/{username}/item/{product_id}/quantity",
                            json={"quantity": quantity}, headers=headers)
    response.raise_for_status()
    return CartItemDTO(**response.json())

@tool
def get_cart_summary(username: str, config: RunnableConfig) -> CartSummaryResponse:
    """Get a summary of the user's cart (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}", 
               "X-User-Name": username}
    response = requests.get(f"{CART_SERVICE_URL}/cart/{username}/summary", headers=headers)
    response.raise_for_status()
    return CartSummaryResponse(**response.json())

@tool
def get_my_coupons(username: str, config: RunnableConfig) -> list:
    """Get all paid and grabbed coupons for the user (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    try:
        response = requests.get(f"{CART_SERVICE_URL}/cart/coupons/paid-and-grabbed/{username}", headers=headers)
        print(f"Coupons API Response Status: {response.status_code}")
        print(f"Coupons API Response: {response.text}")
        response.raise_for_status()
        return [CartItemDTO(**item) for item in response.json()]
    except Exception as e:
        print(f"Coupons API Error: {str(e)}")
        raise ValueError(f"Failed to get coupons: {str(e)}")

@tool
def get_cart(username: str, config: RunnableConfig) -> list:
    """Get all unpaid coupons for the user (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    try:
        response = requests.get(f"{CART_SERVICE_URL}/cart/coupons/unpaid/{username}", headers=headers)
        print(f"Cart API Response Status: {response.status_code}")
        print(f"Cart API Response: {response.text}")
        response.raise_for_status()
        return [CartItemDTO(**item) for item in response.json()]
    except Exception as e:
        print(f"Cart API Error: {str(e)}")
        raise ValueError(f"Failed to get cart: {str(e)}")


# -------------------------------
# PAYMENT SERVICE TOOLS
# -------------------------------


@tool
def confirm_payment(order_id: str, username: str, config: RunnableConfig) -> dict:
    """Confirm the payment for an order (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    response = requests.put(f"{PAYMENT_SERVICE_URL}/payments/confirmPayment/{order_id}/{username}", headers=headers)
    response.raise_for_status()
    return {"message": response.text}



@tool
def proceed_to_pay(username: str, config: RunnableConfig) -> dict:
    """Initiate payment process and return payment URL (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    response = requests.post(f"{PAYMENT_SERVICE_URL}/payments/create/{username}", headers=headers)
    response.raise_for_status()
    order_data = CreateOrderResponse(**response.json())
    
    # Use correct attribute name: orderId (not order_id)
    payment_url = f"http://localhost:4200/payment?orderId={order_data.orderId}&amount={order_data.amount}"
    
    return {
        "order_id": order_data.orderId,
        "amount": order_data.amount,
        "status": order_data.status,
        "payment_url": payment_url,
        "message": f"Click the link below to complete payment of ₹{order_data.amount}:\n{payment_url}"
    }

