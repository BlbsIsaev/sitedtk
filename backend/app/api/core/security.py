from datetime import datetime, timedelta
from typing import Optional
import hashlib
import secrets
import base64
from fastapi import Header
import json
from ..core.config import settings

# Простая реализация JWT без сложных зависимостей
import hmac

def get_password_hash(password: str) -> str:
    """Создание хеша пароля с солью"""
    if not password:
        return None
    
    # Генерируем случайную соль
    salt = secrets.token_bytes(16)
    
    # Создаем хеш: sha256(пароль + соль)
    hash_obj = hashlib.sha256()
    hash_obj.update(password.encode('utf-8'))
    hash_obj.update(salt)
    password_hash = hash_obj.digest()
    
    # Сохраняем соль и хеш вместе
    result = {
        'hash': base64.b64encode(password_hash).decode('ascii'),
        'salt': base64.b64encode(salt).decode('ascii'),
        'algo': 'sha256'
    }
    
    return json.dumps(result)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверка пароля"""
    if not plain_password or not hashed_password:
        return False
    
    try:
        # Парсим сохраненный хеш
        stored_data = json.loads(hashed_password)
        stored_hash = base64.b64decode(stored_data['hash'])
        salt = base64.b64decode(stored_data['salt'])
        
        # Вычисляем хеш введенного пароля с той же солью
        hash_obj = hashlib.sha256()
        hash_obj.update(plain_password.encode('utf-8'))
        hash_obj.update(salt)
        computed_hash = hash_obj.digest()
        
        # Сравниваем хеши
        return hmac.compare_digest(stored_hash, computed_hash)
    except:
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Создание простого JWT токена"""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    payload = data.copy()
    payload.update({
        "exp": expire.timestamp(),
        "iat": datetime.utcnow().timestamp()
    })
    
    # Кодируем payload
    payload_json = json.dumps(payload, default=str)
    payload_encoded = base64.b64encode(payload_json.encode('utf-8')).decode('ascii')
    
    # Создаем подпись
    signature = hmac.new(
        settings.SECRET_KEY.encode('utf-8'),
        payload_encoded.encode('utf-8'),
        hashlib.sha256
    ).digest()
    signature_encoded = base64.b64encode(signature).decode('ascii')
    
    # Формируем JWT: payload.signature
    return f"{payload_encoded}.{signature_encoded}"

async def verify_token(
    token: Optional[str] = None,
    authorization: Optional[str] = Header(None)
) -> Optional[dict]:
    """Проверка JWT токена из query параметра или заголовка"""
    
    # Если токен пришел в заголовке Authorization
    if authorization:
        try:
            # Извлекаем токен из "Bearer <token>"
            scheme, auth_token = authorization.split()
            if scheme.lower() == "bearer":
                token = auth_token
        except ValueError:
            pass
    
    # Если токен не найден
    if not token:
        return None
    
    try:
        parts = token.split('.')
        if len(parts) != 2:
            return None
        
        payload_encoded, signature_encoded = parts
        
        # Проверяем подпись
        expected_signature = hmac.new(
            settings.SECRET_KEY.encode('utf-8'),
            payload_encoded.encode('utf-8'),
            hashlib.sha256
        ).digest()
        expected_signature_encoded = base64.b64encode(expected_signature).decode('ascii')
        
        if not hmac.compare_digest(signature_encoded, expected_signature_encoded):
            return None
        
        # Декодируем payload
        payload_json = base64.b64decode(payload_encoded).decode('utf-8')
        payload = json.loads(payload_json)
        
        # Проверяем срок действия
        if datetime.utcnow().timestamp() > payload.get('exp', 0):
            return None
        
        return payload
    except:
        return None