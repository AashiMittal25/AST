import requests
from langchain.tools import Tool
from models.product_dto import ProductDTO
from utility.config import PRODUCT_SERVICE_URL

# -------------------------------
# PUBLIC/PRIMARY AGENT TOOLS
# -------------------------------

@Tool(name="GetAllCoupons", description="Get all available coupons", return_direct=True)
def get_all_coupons():
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/all")
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@Tool(name="GetCouponsByType", description="Get coupons by their type", return_direct=True)
def get_by_type(type_name: str):
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/type/{type_name}")
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@Tool(name="GetCouponsByCategory", description="Get coupons by their category", return_direct=True)
def get_by_category(category: str):
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/category/{category}")
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@Tool(name="GetCouponsByCompany", description="Get coupons by the company name", return_direct=True)
def get_by_company(company: str):
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/company/{company}")
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]

@Tool(name="GetActiveCoupons", description="Get all active coupons", return_direct=True)
def get_active_coupons():
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/active/true")
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]
    
@Tool(name="GetInactiveCoupons", description="Get all inactive coupons", return_direct=True)
def get_inactive_coupons():
    response = requests.get(f"{PRODUCT_SERVICE_URL}/products/active/false")
    response.raise_for_status()
    return [ProductDTO(**prod) for prod in response.json()]
