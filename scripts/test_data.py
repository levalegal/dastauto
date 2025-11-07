import sys
import os
import random
from datetime import datetime, timedelta
# Устанавливаем UTF-8 кодировку для вывода
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.database import Database
from core.barcode_manager import BarcodeManager


def add_test_data():
    db = Database()
    barcode_manager = BarcodeManager()
    
    print("Добавление 50 тестовых товаров...")
    
    # Категории товаров
    categories = [
        "Моющие средства",
        "Чистящие средства",
        "Отбеливатели",
        "Средства для стирки",
        "Средства для посуды",
        "Туалетная бумага",
        "Бумажные полотенца",
        "Салфетки",
        "Губки для посуды",
        "Перчатки"
    ]
    
    # Названия товаров
    product_names = [
        "Fairy для посуды",
        "Мистер Мускул",
        "Comet",
        "Доместос",
        "Calgon",
        "Tide",
        "Persil",
        "Ariel",
        "Лоск",
        "Пемолюкс",
        "Санфор",
        "Vanish",
        "Cif",
        "Миф",
        "Sorti",
        "Биолан",
        "Ушастый нянь",
        "Аист",
        "Лоск Антипятно",
        "Пемолюкс Универсал",
        "Туалетная бумага 2-слойная",
        "Туалетная бумага 3-слойная",
        "Бумажные полотенца 2-слойные",
        "Бумажные полотенца 3-слойные",
        "Влажные салфетки",
        "Сухие салфетки",
        "Губка для посуды",
        "Губка для ванной",
        "Перчатки резиновые",
        "Перчатки хозяйственные",
        "Средство для мытья окон",
        "Средство для чистки духовки",
        "Средство для чистки унитаза",
        "Средство для мытья полов",
        "Средство для мытья ковров",
        "Освежитель воздуха",
        "Антистатик",
        "Средство от насекомых",
        "Средство для чистки серебра",
        "Средство для чистки меди",
        "Средство для мытья посуды в посудомойке",
        "Таблетки для посудомойки",
        "Соль для посудомойки",
        "Ополаскиватель для посудомойки",
        "Средство для мытья стекол",
        "Средство для чистки плиты",
        "Средство для чистки раковины",
        "Средство для чистки ванной",
        "Средство для чистки кафеля",
        "Средство для чистки мебели"
    ]
    
    # Описания товаров
    descriptions = [
        "Средство для мытья посуды, 500 мл",
        "Универсальное чистящее средство, 750 мл",
        "Чистящий порошок, 400 г",
        "Отбеливатель и дезинфектор, 1 л",
        "Смягчитель воды для стирки, 800 г",
        "Стиральный порошок, 3 кг",
        "Стиральный порошок автомат, 4.5 кг",
        "Стиральный порошок для цветного белья, 2.5 кг",
        "Стиральный порошок для белого белья, 3 кг",
        "Гель для стирки, 2 л",
        "Отбеливатель для белого белья, 1 л",
        "Пятновыводитель, 500 мл",
        "Крем для чистки, 500 мл",
        "Гель для мытья посуды, 750 мл",
        "Стиральный порошок, 1 кг",
        "Экологичное средство для стирки, 1.5 кг",
        "Детский стиральный порошок, 2 кг",
        "Стиральный порошок с отбеливателем, 3 кг",
        "Стиральный порошок для деликатных тканей, 1 кг",
        "Концентрированный стиральный порошок, 2 кг",
        "Туалетная бумага, 8 рулонов",
        "Туалетная бумага, 12 рулонов",
        "Туалетная бумага, 16 рулонов",
        "Бумажные полотенца, 2 рулона",
        "Бумажные полотенца, 4 рулона",
        "Влажные салфетки, 80 шт",
        "Влажные салфетки, 120 шт",
        "Сухие салфетки, 100 шт",
        "Губка для посуды, 3 шт",
        "Губка для ванной, 2 шт",
        "Перчатки резиновые, пара",
        "Перчатки хозяйственные, 2 пары",
        "Средство для мытья окон, 500 мл",
        "Средство для чистки духовки, 500 мл",
        "Средство для чистки унитаза, 500 мл",
        "Средство для мытья полов, 1 л",
        "Средство для мытья ковров, 500 мл",
        "Освежитель воздуха, 250 мл",
        "Антистатик, 200 мл",
        "Средство от насекомых, 300 мл",
        "Средство для чистки серебра, 200 мл",
        "Средство для чистки меди, 200 мл",
        "Средство для мытья посуды в посудомойке, 750 мл",
        "Таблетки для посудомойки, 30 шт",
        "Соль для посудомойки, 1.5 кг",
        "Ополаскиватель для посудомойки, 500 мл",
        "Средство для мытья стекол, 500 мл",
        "Средство для чистки плиты, 500 мл",
        "Средство для чистки раковины, 500 мл",
        "Средство для чистки ванной, 500 мл"
    ]
    
    added_products = []
    
    for i in range(50):
        # Выбираем случайные данные
        name = random.choice(product_names)
        description = random.choice(descriptions)
        category = random.choice(categories)
        price = round(random.uniform(50.0, 1000.0), 2)
        quantity = random.randint(0, 200)
        min_quantity = random.randint(0, 50)
        
        # Добавляем товар
        product_id = db.add_product(
            name=f"{name} #{i+1}",
            description=description,
            price=price,
            quantity=quantity,
            category=category,
            min_quantity=min_quantity
        )
        
        # Генерируем штрих-код
        barcode = barcode_manager.generate_unique_barcode(product_id)
        db.update_product(
            product_id,
            name=f"{name} #{i+1}",
            description=description,
            price=price,
            quantity=quantity,
            category=category,
            min_quantity=min_quantity,
            barcode=barcode
        )
        
        added_products.append(product_id)
        print(f"Добавлен товар #{i+1}: {name} #{i+1} (ID: {product_id}, Штрих-код: {barcode})")
    
    print(f"\n[OK] Добавлено {len(added_products)} товаров")
    
    # Добавляем предложения между товарами
    print("\nДобавление предложений...")
    suggestions_count = 0
    for i in range(min(20, len(added_products) - 1)):
        main_id = added_products[i]
        suggested_id = random.choice([p for p in added_products if p != main_id])
        try:
            db.add_suggestion(main_id, suggested_id)
            suggestions_count += 1
        except:
            pass  # Игнорируем дубликаты
    print(f"[OK] Добавлено {suggestions_count} предложений")
    
    # Добавляем покупки
    print("\nДобавление покупок...")
    customers = ["Иван Иванов", "Мария Петрова", "Петр Сидоров", "Анна Козлова", 
                 "Сергей Волков", "Елена Смирнова", "Дмитрий Лебедев", "Ольга Новикова"]
    purchases_count = 0
    for i in range(min(30, len(added_products))):
        product_id = random.choice(added_products)
        product = db.get_product(product_id)
        if product:
            quantity = random.randint(1, 5)
            price = product['price']
            customer = random.choice(customers)
            # Случайная дата за последние 30 дней
            days_ago = random.randint(0, 30)
            purchase_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
            
            # Добавляем покупку напрямую в базу
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO purchases (product_id, quantity, price, purchase_date, customer_name)
                VALUES (?, ?, ?, ?, ?)
            """, (product_id, quantity, price, purchase_date, customer))
            conn.commit()
            conn.close()
            purchases_count += 1
    
    print(f"[OK] Добавлено {purchases_count} покупок")
    
    print("\n" + "="*50)
    print("[OK] Тестовые данные успешно добавлены!")
    print("="*50)
    print(f"Товаров: {len(added_products)}")
    print(f"Предложений: {suggestions_count}")
    print(f"Покупок: {purchases_count}")


if __name__ == "__main__":
    add_test_data()
