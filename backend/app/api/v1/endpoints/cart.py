from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List

from api.db.session import get_db
from api.models.init import User as UserModel, Cart as CartModel, CartItem as CartItemModel, Product as ProductModel
from api.schemas.init import CartItemCreate, CartSchema
from api.core.security import verify_token

router = APIRouter()

def get_current_user(token: str = Depends(verify_token), db: Session = Depends(get_db)):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    email = token.get("sub")
    user = db.query(UserModel).filter(UserModel.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/", response_model=CartSchema)
async def get_cart(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    # Загружаем корзину с товарами и их деталями
    cart = db.query(CartModel)\
        .filter(CartModel.user_id == current_user.id)\
        .options(
            joinedload(CartModel.items).joinedload(CartItemModel.product)
        )\
        .first()
    
    if not cart:
        # Создаем корзину, если её нет
        cart = CartModel(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
        # После создания нужно загрузить связи
        cart = db.query(CartModel)\
            .filter(CartModel.id == cart.id)\
            .options(
                joinedload(CartModel.items).joinedload(CartItemModel.product)
            )\
            .first()
    
    return cart

@router.post("/items/", response_model=CartSchema)
async def add_to_cart(
    item: CartItemCreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Получаем или создаем корзину
    cart = db.query(CartModel).filter(CartModel.user_id == current_user.id).first()
    if not cart:
        cart = CartModel(user_id=current_user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    # Проверяем товар
    product = db.query(ProductModel).filter(ProductModel.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Проверяем, есть ли уже этот товар в корзине
    existing_item = db.query(CartItemModel).filter(
        CartItemModel.cart_id == cart.id,
        CartItemModel.product_id == item.product_id
    ).first()
    
    if existing_item:
        existing_item.quantity += item.quantity
    else:
        cart_item = CartItemModel(
            cart_id=cart.id,
            product_id=item.product_id,
            quantity=item.quantity
        )
        db.add(cart_item)
    
    db.commit()
    
    # Загружаем обновленную корзину с товарами
    cart = db.query(CartModel)\
        .filter(CartModel.id == cart.id)\
        .options(
            joinedload(CartModel.items).joinedload(CartItemModel.product)
        )\
        .first()
    
    return cart

@router.delete("/items/{item_id}")
async def remove_from_cart(
    item_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart = db.query(CartModel).filter(CartModel.user_id == current_user.id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")
    
    item = db.query(CartItemModel).filter(
        CartItemModel.id == item_id,
        CartItemModel.cart_id == cart.id
    ).first()
    
    if not item:
        raise HTTPException(status_code=404, detail="Item not found in cart")
    
    db.delete(item)
    db.commit()
    
    return {"message": "Item removed from cart"}

@router.get("/debug")
async def debug_cart(current_user = Depends(get_current_user), db: Session = Depends(get_db)):
    """Эндпоинт для отладки - показывает сырые данные"""
    cart = db.query(CartModel).filter(CartModel.user_id == current_user.id).first()
    
    if not cart:
        return {"message": "Корзина не найдена", "user_id": current_user.id}
    
    # Получаем элементы корзины
    items = db.query(CartItemModel).filter(CartItemModel.cart_id == cart.id).all()
    
    return {
        "cart_id": cart.id,
        "user_id": cart.user_id,
        "created_at": cart.created_at.isoformat() if cart.created_at else None,
        "updated_at": cart.updated_at.isoformat() if cart.updated_at else None,
        "items": [
            {
                "id": item.id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "cart_id": item.cart_id
            }
            for item in items
        ],
        "cart_model_fields": dir(cart)  # Показываем все поля модели
    }

@router.get("/test-schema")
async def test_schema():
    """Тест схемы без БД"""
    from datetime import datetime
    
    test_data = {
        "id": 1,
        "user_id": 1,
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
        "items": []
    }
    
    try:
        cart_schema = CartSchema(**test_data)
        return {"success": True, "data": cart_schema.dict()}
    except Exception as e:
        return {"success": False, "error": str(e), "test_data": test_data}