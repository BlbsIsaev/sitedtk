import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.api.db.session import SessionLocal
from app.api.models.init import Product, User
import hashlib
import secrets

# Простая функция для хеширования пароля
def hash_password(password: str) -> str:
    salt = secrets.token_hex(8)
    hash_input = f"{password}{salt}"
    return f"{hashlib.sha256(hash_input.encode()).hexdigest()}:{salt}"

def seed_data():
    # Создаем сессию напрямую
    db = SessionLocal()
    
    try:
        print("🧹 Очищаем старые данные...")
        
        # Очищаем таблицы в правильном порядке (из-за внешних ключей)
        db.query(Product).delete()
        
        print("📦 Создаем товары...")
        
        # Создаем тестовые товары
        products = [
            Product(
                name="Ноутбук Dell XPS 13",
                description="13-дюймовый ультрабук с процессором Intel Core i7, 16GB RAM, 512GB SSD",
                price=1299.99,
                category="Электроника",
                stock_quantity=10,
                image_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&auto=format&fit=crop"
            ),
            Product(
                name="Смартфон iPhone 15 Pro",
                description="Смартфон Apple с камерой 48 Мп, процессором A17 Pro, 256GB",
                price=999.99,
                category="Электроника",
                stock_quantity=25,
                image_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400&auto=format&fit=crop"
            ),
            Product(
                name="Наушники Sony WH-1000XM5",
                description="Беспроводные наушники с шумоподавлением",
                price=349.99,
                category="Электроника",
                stock_quantity=15,
                image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&auto=format&fit=crop"
            ),
            Product(
                name="Футболка мужская хлопковая",
                description="Хлопковая футболка, черный цвет, все размеры",
                price=24.99,
                category="Одежда",
                stock_quantity=50,
                image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400&auto=format&fit=crop"
            ),
            Product(
                name="Джинсы Levi's 501",
                description="Классические джинсы прямого кроя, синий деним",
                price=89.99,
                category="Одежда",
                stock_quantity=30,
                image_url="https://images.unsplash.com/photo-1542272604-787c3835535d?w=400&auto=format&fit=crop"
            ),
        ]
        
        # Добавляем товары в БД
        for product in products:
            db.add(product)
        
        # Фиксируем изменения
        db.commit()
        
        print("👤 Создаем тестового пользователя...")
        
        # Создаем тестового пользователя
        test_user = User(
            email="test@example.com",
            username="testuser",
            full_name="Тестовый Пользователь",
            hashed_password=hash_password("password123")
        )
        db.add(test_user)
        db.commit()
        
        print(f"✅ Успешно добавлено {len(products)} товаров!")
        print("✅ Тестовый пользователь создан:")
        print("   Email: test@example.com")
        print("   Пароль: password123")
        
        # Проверяем
        product_count = db.query(Product).count()
        user_count = db.query(User).count()
        print(f"\n📊 Статистика:")
        print(f"   Товаров в базе: {product_count}")
        print(f"   Пользователей в базе: {user_count}")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()