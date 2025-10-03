import requests
from langchain_core.tools import tool
from models.product_dto import ProductDTO
from utility.config import PRODUCT_SERVICE_URL

# -------------------------------
# PRODUCT AGENT TOOLS
# -------------------------------
@tool
def add_product(product: ProductDTO, jwt_token: str = "") -> ProductDTO:
    """Add a new product (admin only)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.post(f"{PRODUCT_SERVICE_URL}/products/admin/add",
                             json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@tool
def update_product(product_id: int, product: ProductDTO, jwt_token: str = "") -> ProductDTO:
    """Update an existing product (admin only)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.put(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}",
                            json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@tool
def delete_product(product_id: int, jwt_token: str = "") -> dict:
    """Delete a product (admin only)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.delete(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Product deleted successfully"}

@tool
def get_my_coupons(username: str, jwt_token: str = "") -> list:
    """Get all coupons purchased by the user"""
    # This could call cart-service for user's purchased coupons 
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/company/{username}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]