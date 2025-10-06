import requests
from langchain_core.tools import tool
from models.product_dto import ProductDTO
from utility.config import PRODUCT_SERVICE_URL

# Global variable to store JWT token for tools
_jwt_token = ""

def set_jwt_token(token: str):
    """Set JWT token for tools to use"""
    global _jwt_token
    _jwt_token = token

# -------------------------------
# PRODUCT AGENT TOOLS
# -------------------------------
@tool
def add_product(product: ProductDTO) -> ProductDTO:
    """Add a new product (admin only)"""
    headers = {"Authorization": f"Bearer {_jwt_token}"} if _jwt_token else {}
    response = requests.post(f"{PRODUCT_SERVICE_URL}/products/admin/add",
                             json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@tool
def update_product(product_id: int, product: ProductDTO) -> ProductDTO:
    """Update an existing product (admin only)"""
    headers = {"Authorization": f"Bearer {_jwt_token}"} if _jwt_token else {}
    response = requests.put(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}",
                            json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@tool
def delete_product(product_id: int) -> dict:
    """Delete a product (admin only)"""
    headers = {"Authorization": f"Bearer {_jwt_token}"} if _jwt_token else {}
    response = requests.delete(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Product deleted successfully"}

@tool
def get_my_coupons(username: str) -> list:
    """Get all coupons purchased by the user"""
    headers = {"Authorization": f"Bearer {_jwt_token}"} if _jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/company/{username}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]