from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: Optional[str] = None
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: Optional[str] = None
    google_token: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# Измените User на UserSchema или UserResponse
class UserSchema(BaseModel):  # Было User
    id: int
    email: EmailStr
    username: Optional[str] = None
    full_name: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserSchema  # Обновите здесь тоже

# Product Schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None
    category: Optional[str] = None
    stock_quantity: int = 0

class ProductCreate(ProductBase):
    pass

# Измените Product на ProductSchema
class ProductSchema(BaseModel):  # Было Product
    id: int
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None
    category: Optional[str] = None
    stock_quantity: int = 0
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Cart Schemas
class CartItemBase(BaseModel):
    product_id: int
    quantity: int = 1

class CartItemCreate(CartItemBase):
    pass

# Измените CartItem на CartItemSchema
class CartItemSchema(BaseModel):  # Было CartItem
    id: int
    product_id: int
    quantity: int = 1
    product: ProductSchema  # Используем ProductSchema
    
    class Config:
        from_attributes = True

class CartSchema(BaseModel):
    id: int
    user_id: int
    items: List[CartItemSchema] = []  # Используем CartItemSchema
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True