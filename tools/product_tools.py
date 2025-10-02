import requests
from langchain.tools import Tool
from models.product_dto import ProductDTO
from utility.config import PRODUCT_SERVICE_URL

# -------------------------------
# PRODUCT AGENT TOOLS
# -------------------------------
@Tool(name="AddProduct", description="Add a new product (admin only)", return_direct=True)
def add_product(product: ProductDTO, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}"}
    response = requests.post(f"{PRODUCT_SERVICE_URL}/products/admin/add",
                             json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@Tool(name="UpdateProduct", description="Update an existing product (admin only)", return_direct=True)
def update_product(product_id: int, product: ProductDTO, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}"}
    response = requests.put(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}",
                            json=product.dict(), headers=headers)
    response.raise_for_status()
    return ProductDTO(**response.json())

@Tool(name="DeleteProduct", description="Delete a product (admin only)", return_direct=True)
def delete_product(product_id: int, session_token: str):
    headers = {"Authorization": f"Bearer {session_token}"}
    response = requests.delete(f"{PRODUCT_SERVICE_URL}/products/admin/{product_id}", headers=headers)
    if response.status_code != 204:
        response.raise_for_status()
    return {"message": "Product deleted successfully"}

@Tool(name="GetMyCoupons", description="Get all coupons purchased by the user", return_direct=True)
def get_my_coupons(username: str, session_token: str):
    # This could call cart-service for user’s purchased coupons 
    headers = {"Authorization": f"Bearer {session_token}"}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/company/{username}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]
