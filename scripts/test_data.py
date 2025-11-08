import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.database import Database


def add_test_data():
    db = Database()
    
    print("Добавление товаров...")
    
    product1_id = db.add_product(
        "Fairy для посуды",
        "Средство для мытья посуды, 500 мл",
        150.0,
        50,
        "Моющие средства"
    )
    
    product2_id = db.add_product(
        "Мистер Мускул",
        "Универсальное чистящее средство, 750 мл",
        180.0,
        30,
        "Моющие средства"
    )
    
    product3_id = db.add_product(
        "Comet",
        "Чистящий порошок, 400 г",
        85.0,
        40,
        "Чистящие средства"
    )
    
    product4_id = db.add_product(
        "Доместос",
        "Отбеливатель и дезинфектор, 1 л",
        120.0,
        25,
        "Отбеливатели"
    )
    
    product5_id = db.add_product(
        "Calgon",
        "Смягчитель воды для стирки, 800 г",
        350.0,
        20,
        "Средства для стирки"
    )
    
    product6_id = db.add_product(
        "Tide",
        "Стиральный порошок, 3 кг",
        450.0,
        15,
        "Средства для стирки"
    )
    
    print(f"Добавлено 6 товаров")
    
    print("Добавление предложений...")
    
    db.add_suggestion(product1_id, product5_id)
    db.add_suggestion(product1_id, product6_id)
    db.add_suggestion(product2_id, product3_id)
    db.add_suggestion(product3_id, product4_id)
    db.add_suggestion(product6_id, product5_id)
    
    print("Добавлено 5 предложений")
    
    print("Добавление покупок...")
    
    db.add_purchase(product1_id, 2, 150.0, "Иван Иванов")
    db.add_purchase(product2_id, 1, 180.0, "Мария Петрова")
    db.add_purchase(product3_id, 3, 85.0, "Петр Сидоров")
    db.add_purchase(product5_id, 1, 350.0, "Иван Иванов")
    db.add_purchase(product1_id, 1, 150.0, "Анна Козлова")
    
    print("Добавлено 5 покупок")
    print("\nТестовые данные успешно добавлены!")


if __name__ == "__main__":
    add_test_data()

