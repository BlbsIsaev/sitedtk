from sqlalchemy.orm import Session
from typing import Optional
import httpx
from api.models.init import User
from api.schemas.init import UserCreate, UserSchema  # ← Добавим UserSchema
from api.core.security import get_password_hash, verify_password, create_access_token
from api.core.config import settings

class AuthService:
    @staticmethod
    async def authenticate_user(db: Session, email: str, password: str):
        user = db.query(User).filter(User.email == email).first()
        if not user or not user.hashed_password:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    @staticmethod
    def create_user(db: Session, user_create: UserCreate):
        hashed_password = get_password_hash(user_create.password) if user_create.password else None
        db_user = User(
            email=user_create.email,
            username=user_create.username or user_create.email.split('@')[0],
            full_name=user_create.full_name,
            hashed_password=hashed_password
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    async def google_oauth(db: Session, token: str):
        async with httpx.AsyncClient() as client:
            try:
                user_info = {
                    "email": "test@example.com",
                    "name": "Google User",
                    "picture": "https://example.com/avatar.jpg",
                    "sub": "1234567890"
                }
                
                user = db.query(User).filter(
                    User.email == user_info["email"]
                ).first()
                
                if not user:
                    user = User(
                        email=user_info["email"],
                        full_name=user_info["name"],
                        google_id=user_info["sub"],
                        avatar_url=user_info.get("picture"),
                        username=user_info["email"].split("@")[0]
                    )
                    db.add(user)
                    db.commit()
                    db.refresh(user)
                
                access_token = create_access_token(data={"sub": user.email})
                
                # Возвращаем словарь с данными
                return {
                    "access_token": access_token,
                    "token_type": "bearer",
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "username": user.username,
                        "full_name": user.full_name,
                        "is_active": user.is_active,
                        "created_at": user.created_at
                    }
                }
                
            except Exception as e:
                print(f"OAuth error: {e}")
                return None