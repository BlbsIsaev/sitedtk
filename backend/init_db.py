from app.api.db.session import SessionLocal
from app.api.models import Product, User
from app.api.core.security import get_password_hash

def init_db():
    db = SessionLocal()
    
    # Создаем тестовые товары
    products = [
        Product(
            name="Ноутбук Dell XPS 13",
            description="13-дюймовый ультрабук с процессором Intel Core i7",
            price=1299.99,
            category="electronics",
            stock_quantity=10,
            image_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400"
        ),
        Product(
            name="Смартфон iPhone 15",
            description="Смартфон Apple с камерой 48 Мп",
            price=999.99,
            category="electronics",
            stock_quantity=25,
            image_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w-400"
        ),
        Product(
            name="Футболка мужская",
            description="Хлопковая футболка, черный цвет",
            price=24.99,
            category="clothing",
            stock_quantity=50,
            image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400"
        ),
        Product(
            name="Джинсы Levi's 501",
            description="Классические джинсы прямого кроя",
            price=89.99,
            category="clothing",
            stock_quantity=30,
            image_url="https://images.unsplash.com/photo-1542272604-787c3835535d?w=400"
        ),
        Product(
            name="Книга 'Гарри Поттер'",
            description="Первая книга серии о Гарри Поттере",
            price=19.99,
            category="books",
            stock_quantity=100,
            image_url="https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400"
        ),
    ]
    
    # Добавляем товары в БД
    for product in products:
        db.add(product)
    
    # Создаем тестового пользователя
    test_user = User(
        email="test@example.com",
        username="testuser",
        full_name="Test User",
        hashed_password=get_password_hash("password123")
    )
    db.add(test_user)
    
    try:
        db.commit()
        print("База данных успешно заполнена тестовыми данными!")
    except Exception as e:
        db.rollback()
        print(f"Ошибка: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()