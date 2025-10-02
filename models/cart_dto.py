from pydantic import BaseModel
from typing import List, Optional

class CartItemDTO(BaseModel):
    username: str
    productId: int
    productName: str
    price: float
    quantity: int
    status: Optional[str] = "PENDING"

class CartSummaryResponse(BaseModel):
    productTitles: List[str]
    totalAmount: float
