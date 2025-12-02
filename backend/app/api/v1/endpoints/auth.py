from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional

from api.db.session import get_db
from api.schemas.init import UserCreate, Token, UserSchema, UserLogin
from api.services.auth_service import AuthService
from api.models.init import User
from api.core.config import settings
from api.core.security import create_access_token

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

@router.post("/register", response_model=Token)
async def register(user_create: UserCreate, db: Session = Depends(get_db)):
    # Проверяем, существует ли пользователь
    existing_user = db.query(User).filter(User.email == user_create.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Создаем пользователя
    user = AuthService.create_user(db, user_create)
    
    # Создаем токен
    access_token = create_access_token(data={"sub": user.email})
    
    # Преобразуем модель User в UserSchema
    user_schema = UserSchema.from_orm(user)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_schema  # ← Теперь это UserSchema
    }

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = await AuthService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.email})
    
    # Преобразуем модель User в UserSchema
    user_schema = UserSchema.from_orm(user)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_schema  # ← Теперь это UserSchema
    }

@router.get("/google")
async def google_auth():
    return {
        "auth_url": "https://accounts.google.com/o/oauth2/auth"
    }

@router.get("/google/callback")
async def google_callback(
    code: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Authorization code not provided"
        )
    
    result = await AuthService.google_oauth(db, code)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    
    # Преобразуем user в UserSchema
    result["user"] = UserSchema.from_orm(result["user"])
    
    return result