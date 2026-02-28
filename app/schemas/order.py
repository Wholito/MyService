from pydantic import BaseModel
from datetime import datetime
from app.models.order import OrderStatus

class OrderCreate(BaseModel):
    title: str
    quantity: int

class OrderRead(BaseModel):
    id: int
    title: str
    quantity: int
    status: OrderStatus
    created_at: datetime

   # model_config = ConfigDict(from_attributes=True)


    class Config:
        from_attributes = True
