import requests
from langchain_core.tools import tool
from models.product_dto import ProductDTO
from utility.config import PRODUCT_SERVICE_URL
from langchain_core.runnables import RunnableConfig


# -------------------------------
# PRODUCT AGENT TOOLS
# -------------------------------
@tool
def add_product(product: ProductDTO, config: RunnableConfig) -> ProductDTO:
    """Add a new product (requires login - admin only)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    response = requests.post(f"{PRODUCT_SERVICE_URL}/products/admin/add",
                             json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@tool
def update_product(product_id: int, product: ProductDTO, config: RunnableConfig) -> ProductDTO:
    """Update an existing product (requires login - admin only)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    response = requests.put(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}",
                            json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@tool
def delete_product(product_id: int, config: RunnableConfig) -> dict:
    """Delete a product (requires login - admin only)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    response = requests.delete(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Product deleted successfully"}

@tool
def get_my_coupons(username: str, config: RunnableConfig) -> list:
    """Get all coupons purchased by the user (requires login)"""
    jwt_token = config.get("configurable", {}).get("jwt_token", "")
    if not jwt_token:
        raise ValueError("You must log in first to access that feature.")
    headers = {"Authorization": f"Bearer {jwt_token}"}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/company/{username}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]