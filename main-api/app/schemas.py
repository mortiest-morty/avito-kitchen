from pydantic import BaseModel
from typing import List, Optional

# --- Схемы для Ресторанов ---
class RestaurantCreate(BaseModel):
    name: str
    is_active: str = "true"

class RestaurantResponse(BaseModel):
    id: int
    name: str
    is_active: str

    class Config:
        from_attributes = True

# --- Схемы для Продуктов (Меню) ---
class ProductCreate(BaseModel):
    restaurant_id: int
    name: str
    price: float

class ProductResponse(BaseModel):
    id: int
    restaurant_id: int
    name: str
    price: float

    class Config:
        from_attributes = True

# --- Схемы для Заказов (создадим позже, пока заглушка) ---
class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    restaurant_id: int
    items: List[OrderItemCreate]
    
# --- Схемы для Заказов ---
class OrderResponse(BaseModel):
    id: int
    restaurant_id: int
    status: str
    total_price: float

    class Config:
        from_attributes = True