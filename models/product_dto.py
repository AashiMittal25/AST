from pydantic import BaseModel
from typing import Optional
from datetime import date

class ProductDTO(BaseModel):
    id: Optional[int] = None
    name: str
    type: Optional[str] = None
    companyName: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    price: float
    discount: Optional[float] = 0.0
    startDate: Optional[date] = None
    endDate: Optional[date] = None
    isActive: Optional[bool] = True
    merchantName: Optional[str] = None
    imageURL: Optional[str] = None
