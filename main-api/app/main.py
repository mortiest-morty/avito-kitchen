from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import models, schemas

# Создаем таблицы при запуске (для MVP)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Avito Kitchen API")

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Main API is running!"}

# --- Эндпоинты для Ресторанов ---
@app.post("/restaurants/", response_model=schemas.RestaurantResponse, tags=["Restaurants"])
def create_restaurant(restaurant: schemas.RestaurantCreate, db: Session = Depends(get_db)):
    db_restaurant = models.Restaurant(name=restaurant.name, is_active=str(restaurant.is_active))
    db.add(db_restaurant)
    db.commit()
    db.refresh(db_restaurant)
    return db_restaurant

@app.get("/restaurants/", response_model=list[schemas.RestaurantResponse], tags=["Restaurants"])
def get_restaurants(db: Session = Depends(get_db)):
    return db.query(models.Restaurant).all()

# --- Эндпоинты для Продуктов ---
@app.post("/products/", response_model=schemas.ProductResponse, tags=["Products"])
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    # Проверим, существует ли ресторан
    restaurant = db.query(models.Restaurant).filter(models.Restaurant.id == product.restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@app.get("/restaurants/{restaurant_id}/menu", response_model=list[schemas.ProductResponse], tags=["Products"])
def get_menu(restaurant_id: int, db: Session = Depends(get_db)):
    return db.query(models.Product).filter(models.Product.restaurant_id == restaurant_id).all()

# --- Эндпоинты для Заказов ---
@app.post("/orders/", response_model=schemas.OrderResponse, tags=["Orders"])
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    # 1. Считаем общую стоимость
    total_price = 0.0
    for item in order.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        total_price += product.price * item.quantity

    # 2. Создаем заказ
    db_order = models.Order(restaurant_id=order.restaurant_id, total_price=total_price, status="new")
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    # 3. Сохраняем позиции заказа
    for item in order.items:
        db_item = models.OrderItem(order_id=db_order.id, product_id=item.product_id, quantity=item.quantity)
        db.add(db_item)
    
    db.commit()
    return db_order

@app.get("/orders/", response_model=list[schemas.OrderResponse], tags=["Orders"])
def get_orders(status: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Order)
    if status:
        query = query.filter(models.Order.status == status)
    return query.all()

@app.patch("/orders/{order_id}/status", response_model=schemas.OrderResponse, tags=["Orders"])
def update_order_status(order_id: int, new_status: str, db: Session = Depends(get_db)):
    db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    db_order.status = new_status
    db.commit()
    db.refresh(db_order)
    return db_order