from pydantic import BaseModel

class CreateOrderRequest(BaseModel):
    username: str

class CreateOrderResponse(BaseModel):
    orderId: str
    status: str
    amount: float
