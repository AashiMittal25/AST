import requests
from langchain_core.tools import tool
from models.product_dto import ProductDTO
from utility.config import PRODUCT_SERVICE_URL

# -------------------------------
# PUBLIC/PRIMARY AGENT TOOLS
# -------------------------------

@tool
def get_all_coupons(jwt_token: str = "") -> list:
    """Get all available coupons (public access)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/all", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@tool
def get_by_type(type_name: str, jwt_token: str = "") -> list:
    """Get coupons by their type (public access)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/type/{type_name}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@tool
def get_by_category(category: str, jwt_token: str = "") -> list:
    """Get coupons by their category (public access)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/category/{category}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@tool
def get_by_company(company: str, jwt_token: str = "") -> list:
    """Get coupons by the company name (public access)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/company/{company}", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@tool
def get_active_coupons(jwt_token: str = "") -> list:
    """Get all active coupons (public access)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/active/true", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]
    
@tool
def get_inactive_coupons(jwt_token: str = "") -> list:
    """Get all inactive coupons (public access)"""
    headers = {"Authorization": f"Bearer {jwt_token}"} if jwt_token else {}
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/active/false", headers=headers)
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]
