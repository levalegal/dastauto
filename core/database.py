import sqlite3
import re
import time
from typing import List, Dict, Optional, Tuple
from functools import lru_cache


class Database:
    def __init__(self, db_name: str = "moydodyr.db"):
        self.db_name = db_name
        self._cache = {}
        self._cache_timeout = 300
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                quantity INTEGER DEFAULT 0,
                min_quantity INTEGER DEFAULT 0,
                category TEXT,
                deleted INTEGER DEFAULT 0,
                deleted_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        try:
            cursor.execute("ALTER TABLE products ADD COLUMN min_quantity INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute("ALTER TABLE products ADD COLUMN deleted INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute("ALTER TABLE products ADD COLUMN deleted_at TIMESTAMP")
        except sqlite3.OperationalError:
            pass
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                field_name TEXT NOT NULL,
                old_value TEXT,
                new_value TEXT,
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                customer_name TEXT,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                main_product_id INTEGER NOT NULL,
                suggested_product_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (main_product_id) REFERENCES products (id),
                FOREIGN KEY (suggested_product_id) REFERENCES products (id),
                UNIQUE(main_product_id, suggested_product_id)
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                parent_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_id) REFERENCES categories (id)
            )
        """)
        
        try:
            cursor.execute("ALTER TABLE products ADD COLUMN category_id INTEGER")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category_id ON products(category_id)")
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute("ALTER TABLE products ADD COLUMN barcode TEXT")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode)")
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_deleted ON products(deleted)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_purchases_date ON purchases(purchase_date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_purchases_product ON purchases(product_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_product ON product_history(product_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_suggestions_main ON product_suggestions(main_product_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_categories_parent ON categories(parent_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_categories_name ON categories(name)")
        except sqlite3.OperationalError:
            pass
        

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                search_text TEXT,
                category_id INTEGER,
                price_min REAL,
                price_max REAL,
                quantity_min INTEGER,
                quantity_max INTEGER,
                date_from TEXT,
                date_to TEXT,
                use_regex INTEGER DEFAULT 0,
                sort_by TEXT DEFAULT 'name',
                sort_order TEXT DEFAULT 'ASC',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                use_count INTEGER DEFAULT 0
            )
        """)
        
        try:
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_saved_searches_name ON saved_searches(name)")
        except sqlite3.OperationalError:
            pass
        
        self.migrate_categories_to_table(conn, cursor)
        
        conn.commit()
        conn.close()
    
    def add_product(self, name: str, description: str, price: float,
                    quantity: int = 0, category: str = "", min_quantity: int = 0, 
                    category_id: Optional[int] = None, barcode: Optional[str] = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if category_id is None and category:
            cat = self.get_category_by_name(category)
            if cat:
                category_id = cat['id']
        
        cursor.execute("""
            INSERT INTO products (name, description, price, quantity, category, category_id, min_quantity, barcode)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, description, price, quantity, category, category_id, min_quantity, barcode))
        product_id = cursor.lastrowid
        conn.commit()
        conn.close()
        self.clear_cache()
        return product_id
    
    def get_all_products(self, sort_by: str = "name", order: str = "ASC", include_deleted: bool = False) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        valid_sorts = ["name", "price", "quantity", "category", "created_at"]
        valid_orders = ["ASC", "DESC"]
        sort_by = sort_by if sort_by in valid_sorts else "name"
        order = order if order in valid_orders else "ASC"
        
        if include_deleted:
            cursor.execute(f"SELECT * FROM products ORDER BY {sort_by} {order}")
        else:
            cursor.execute(f"SELECT * FROM products WHERE deleted = 0 ORDER BY {sort_by} {order}")
        
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products
    
    def _get_cache_key(self, *args, **kwargs) -> str:
        """Генерация ключа кэша из параметров"""
        import json
        key_parts = {
            'args': args,
            'kwargs': sorted(kwargs.items()) if kwargs else []
        }

        try:
            return json.dumps(key_parts, sort_keys=True, default=str)
        except (TypeError, ValueError):

            return str(key_parts)
    
    def _get_cached(self, cache_key: str):
        """Получение данных из кэша"""
        if cache_key in self._cache:
            data, timestamp = self._cache[cache_key]
            if time.time() - timestamp < self._cache_timeout:
                return data
            else:
                del self._cache[cache_key]
        return None
    
    def _set_cached(self, cache_key: str, data):
        """Сохранение данных в кэш"""
        self._cache[cache_key] = (data, time.time())
    
    def clear_cache(self):
        """Очистка кэша"""
        self._cache.clear()
    
    def get_products_filtered(self, category: str = None, category_id: int = None, price_min: float = None,
                              price_max: float = None, quantity_min: int = None,
                              quantity_max: int = None, search_text: str = None,
                              sort_by: str = "name", order: str = "ASC", include_deleted: bool = False,
                              date_from: str = None, date_to: str = None,
                              use_regex: bool = False) -> List[Dict]:
        """
        Получение отфильтрованных товаров (обратная совместимость).
        Для пагинации используйте get_products_paginated.
        """
        products, _ = self.get_products_paginated(
            category=category, category_id=category_id, price_min=price_min,
            price_max=price_max, quantity_min=quantity_min, quantity_max=quantity_max,
            search_text=search_text, sort_by=sort_by, order=order,
            include_deleted=include_deleted, date_from=date_from, date_to=date_to,
            use_regex=use_regex, limit=None, offset=None
        )
        return products
    
    def get_products_paginated(self, category: str = None, category_id: int = None, price_min: float = None,
                              price_max: float = None, quantity_min: int = None,
                              quantity_max: int = None, search_text: str = None,
                              sort_by: str = "name", order: str = "ASC", include_deleted: bool = False,
                              date_from: str = None, date_to: str = None,
                              use_regex: bool = False, limit: int = None, offset: int = None) -> Tuple[List[Dict], int]:
        """
        Получение отфильтрованных товаров с поддержкой пагинации и кэширования.
        Возвращает кортеж (список товаров, общее количество).
        """

        cache_key = self._get_cache_key(
            category, category_id, price_min, price_max, quantity_min, quantity_max,
            search_text, sort_by, order, include_deleted, date_from, date_to, use_regex, limit, offset
        )
        cached_result = self._get_cached(cache_key)
        if cached_result is not None:
            return cached_result
        
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        

        count_query = "SELECT COUNT(*) FROM products WHERE 1=1"
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        if not include_deleted:
            query += " AND deleted = 0"
            count_query += " AND deleted = 0"
        
        if category_id:
            query += " AND category_id = ?"
            count_query += " AND category_id = ?"
            params.append(category_id)
        elif category:
            query += " AND category = ?"
            count_query += " AND category = ?"
            params.append(category)
        
        if price_min is not None:
            query += " AND price >= ?"
            count_query += " AND price >= ?"
            params.append(price_min)
        
        if price_max is not None:
            query += " AND price <= ?"
            count_query += " AND price <= ?"
            params.append(price_max)
        
        if quantity_min is not None:
            query += " AND quantity >= ?"
            count_query += " AND quantity >= ?"
            params.append(quantity_min)
        
        if quantity_max is not None:
            query += " AND quantity <= ?"
            count_query += " AND quantity <= ?"
            params.append(quantity_max)
        

        if date_from:
            query += " AND DATE(created_at) >= ?"
            count_query += " AND DATE(created_at) >= ?"
            params.append(date_from)
        
        if date_to:
            query += " AND DATE(created_at) <= ?"
            count_query += " AND DATE(created_at) <= ?"
            params.append(date_to)
        

        if search_text:
            # Для regex валидация выполняется позже при фильтрации результатов
            # Здесь добавляем LIKE поиск для всех случаев, включая штрих-код
            query += " AND (name LIKE ? OR description LIKE ? OR category LIKE ? OR barcode LIKE ?)"
            count_query += " AND (name LIKE ? OR description LIKE ? OR category LIKE ? OR barcode LIKE ?)"
            search_param = f"%{search_text}%"
            params.extend([search_param, search_param, search_param, search_param])
        

        cursor.execute(count_query, params)
        total_count = cursor.fetchone()[0]

        # Валидация и безопасное формирование ORDER BY
        valid_sorts = ["name", "price", "quantity", "category", "created_at"]
        valid_orders = ["ASC", "DESC"]
        sort_by = sort_by if sort_by in valid_sorts else "name"
        order = order if order in valid_orders else "ASC"
        query += f" ORDER BY {sort_by} {order}"

        if limit is not None:
            query += f" LIMIT ?"
            params.append(limit)
            if offset is not None:
                query += f" OFFSET ?"
                params.append(offset)
        
        cursor.execute(query, params)
        products = [dict(row) for row in cursor.fetchall()]
        

        if search_text and use_regex:
            try:
                pattern = re.compile(search_text, re.IGNORECASE)
                products = [
                    p for p in products
                    if pattern.search(p.get('name', '')) or
                       pattern.search(p.get('description', '')) or
                       pattern.search(p.get('category', ''))
                ]

                total_count = len(products)
            except re.error:
                pass
        
        conn.close()
        
        result = (products, total_count)
        self._set_cached(cache_key, result)
        return result
    
    def migrate_categories_to_table(self, conn, cursor):
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] > 0:
            return
        
        cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != ''")
        existing_categories = [row[0] for row in cursor.fetchall()]
        
        for category_name in existing_categories:
            try:
                cursor.execute("""
                    INSERT INTO categories (name, description)
                    VALUES (?, ?)
                """, (category_name, f"Автоматически мигрированная категория"))
            except sqlite3.IntegrityError:
                pass
        
        for category_name in existing_categories:
            cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
            category_row = cursor.fetchone()
            if category_row:
                category_id = category_row[0]
                cursor.execute("""
                    UPDATE products 
                    SET category_id = ?
                    WHERE category = ?
                """, (category_id, category_name))
        
        conn.commit()
    
    def get_categories(self) -> List[str]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM categories ORDER BY name")
        categories = [row[0] for row in cursor.fetchall()]
        if not categories:
            cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != '' ORDER BY category")
            categories = [row[0] for row in cursor.fetchall()]
        conn.close()
        return categories
    
    def get_categories_tree(self) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.*, 
                   COUNT(p.id) as product_count,
                   (SELECT name FROM categories WHERE id = c.parent_id) as parent_name
            FROM categories c
            LEFT JOIN products p ON p.category_id = c.id AND p.deleted = 0
            GROUP BY c.id
            ORDER BY CASE WHEN c.parent_id IS NULL THEN 0 ELSE 1 END, c.parent_id, c.name
        """)
        categories = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return categories
    
    def get_category(self, category_id: int) -> Optional[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def get_category_by_name(self, name: str) -> Optional[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def add_category(self, name: str, description: str = "", parent_id: Optional[int] = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO categories (name, description, parent_id)
            VALUES (?, ?, ?)
        """, (name, description, parent_id))
        category_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return category_id
    
    def update_category(self, category_id: int, name: str, description: str = "", parent_id: Optional[int] = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        old_category = self.get_category(category_id)
        if old_category and old_category['name'] != name:
            cursor.execute("""
                UPDATE products 
                SET category = ?
                WHERE category_id = ?
            """, (name, category_id))
        
        cursor.execute("""
            UPDATE categories 
            SET name = ?, description = ?, parent_id = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (name, description, parent_id, category_id))
        conn.commit()
        conn.close()
    
    def delete_category(self, category_id: int, force: bool = False):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM products WHERE category_id = ?", (category_id,))
        product_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM categories WHERE parent_id = ?", (category_id,))
        child_count = cursor.fetchone()[0]
        
        if product_count > 0 and not force:
            raise ValueError(f"Категория используется {product_count} товарами. Удаление невозможно.")
        
        if child_count > 0 and not force:
            raise ValueError(f"Категория имеет {child_count} подкатегорий. Удаление невозможно.")
        
        if force:
            cursor.execute("UPDATE products SET category_id = NULL WHERE category_id = ?", (category_id,))
            cursor.execute("UPDATE categories SET parent_id = NULL WHERE parent_id = ?", (category_id,))
        
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        conn.commit()
        conn.close()
    
    def get_category_children(self, category_id: int) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.*, 
                   COUNT(p.id) as product_count
            FROM categories c
            LEFT JOIN products p ON p.category_id = c.id AND p.deleted = 0
            WHERE c.parent_id = ?
            GROUP BY c.id
            ORDER BY c.name
        """, (category_id,))
        children = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return children
    
    def get_category_path(self, category_id: int) -> List[Dict]:
        path = []
        current_id = category_id
        
        while current_id:
            category = self.get_category(current_id)
            if category:
                path.insert(0, category)
                current_id = category.get('parent_id')
            else:
                break
        
        return path
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def update_product(self, product_id: int, name: str, description: str,
                       price: float, quantity: int, category: str, min_quantity: int = 0, 
                       category_id: Optional[int] = None, barcode: Optional[str] = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if category_id is None and category:
            cat = self.get_category_by_name(category)
            if cat:
                category_id = cat['id']
        
        old_product = self.get_product(product_id)
        if old_product:
            if old_product['name'] != name:
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'name', old_product['name'], name))
            
            if old_product.get('description', '') != description:
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'description', old_product.get('description', ''), description))
            
            if old_product['price'] != price:
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'price', str(old_product['price']), str(price)))
            
            if old_product['quantity'] != quantity:
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'quantity', str(old_product['quantity']), str(quantity)))
            
            if old_product.get('category', '') != category:
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'category', old_product.get('category', ''), category))
            
            if old_product.get('min_quantity', 0) != min_quantity:
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'min_quantity', str(old_product.get('min_quantity', 0)), str(min_quantity)))
            
            if old_product.get('barcode', '') != (barcode or ''):
                cursor.execute("""
                    INSERT INTO product_history (product_id, field_name, old_value, new_value)
                    VALUES (?, ?, ?, ?)
                """, (product_id, 'barcode', old_product.get('barcode', '') or '', barcode or ''))
        
        cursor.execute("""
            UPDATE products 
            SET name = ?, description = ?, price = ?, quantity = ?, 
                category = ?, category_id = ?, min_quantity = ?, barcode = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (name, description, price, quantity, category, category_id, min_quantity, barcode, product_id))
        conn.commit()
        conn.close()
        self.clear_cache()
    
    def get_product_history(self, product_id: int) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM product_history
            WHERE product_id = ?
            ORDER BY changed_at DESC
        """, (product_id,))
        history = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return history
    
    def get_low_stock_products(self) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM products 
            WHERE quantity <= min_quantity AND min_quantity > 0
            ORDER BY quantity ASC
        """)
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products
    
    def delete_product(self, product_id: int, soft_delete: bool = True):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if soft_delete:
            cursor.execute("""
                UPDATE products 
                SET deleted = 1, deleted_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (product_id,))
        else:
            cursor.execute("DELETE FROM product_suggestions WHERE main_product_id = ? OR suggested_product_id = ?",
                          (product_id, product_id))
            cursor.execute("DELETE FROM product_history WHERE product_id = ?", (product_id,))
            cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        
        conn.commit()
        conn.close()
        self.clear_cache()
    
    def restore_product(self, product_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE products 
            SET deleted = 0, deleted_at = NULL
            WHERE id = ?
        """, (product_id,))
        conn.commit()
        conn.close()
        self.clear_cache()
    
    def get_deleted_products(self) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM products 
            WHERE deleted = 1
            ORDER BY deleted_at DESC
        """)
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products
    
    def permanently_delete_product(self, product_id: int):
        self.delete_product(product_id, soft_delete=False)
    
    def add_purchase(self, product_id: int, quantity: int, price: float,
                     customer_name: str = ""):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO purchases (product_id, quantity, price, customer_name)
            VALUES (?, ?, ?, ?)
        """, (product_id, quantity, price, customer_name))
        cursor.execute("""
            UPDATE products SET quantity = quantity - ? WHERE id = ?
        """, (quantity, product_id))
        conn.commit()
        conn.close()
    
    def get_purchase_history(self, limit: int = 100) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.*, pr.name as product_name, pr.category
            FROM purchases p
            JOIN products pr ON p.product_id = pr.id
            ORDER BY p.purchase_date DESC
            LIMIT ?
        """, (limit,))
        purchases = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return purchases
    
    def add_suggestion(self, main_product_id: int, suggested_product_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO product_suggestions (main_product_id, suggested_product_id)
                VALUES (?, ?)
            """, (main_product_id, suggested_product_id))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()
    
    def get_suggestions(self, main_product_id: int) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.*, ps.id as suggestion_id
            FROM products p
            JOIN product_suggestions ps ON p.id = ps.suggested_product_id
            WHERE ps.main_product_id = ?
        """, (main_product_id,))
        suggestions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return suggestions
    
    def delete_suggestion(self, main_product_id: int, suggested_product_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM product_suggestions 
            WHERE main_product_id = ? AND suggested_product_id = ?
        """, (main_product_id, suggested_product_id))
        conn.commit()
        conn.close()
    
    def get_all_suggestions(self) -> List[Dict]:
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ps.*, 
                   mp.name as main_product_name,
                   sp.name as suggested_product_name
            FROM product_suggestions ps
            JOIN products mp ON ps.main_product_id = mp.id
            JOIN products sp ON ps.suggested_product_id = sp.id
            ORDER BY mp.name
        """)
        suggestions = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return suggestions
    

    def save_search(self, name: str, search_text: str = None, category_id: int = None,
                    price_min: float = None, price_max: float = None,
                    quantity_min: int = None, quantity_max: int = None,
                    date_from: str = None, date_to: str = None,
                    use_regex: bool = False, sort_by: str = "name", sort_order: str = "ASC") -> int:
        """Сохранение поискового запроса"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO saved_searches 
            (name, search_text, category_id, price_min, price_max, quantity_min, quantity_max,
             date_from, date_to, use_regex, sort_by, sort_order)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, search_text, category_id, price_min, price_max, quantity_min, quantity_max,
              date_from, date_to, 1 if use_regex else 0, sort_by, sort_order))
        search_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return search_id
    
    def get_saved_searches(self) -> List[Dict]:
        """Получение всех сохраненных поисковых запросов"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM saved_searches
            ORDER BY last_used DESC, use_count DESC
        """)
        searches = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return searches
    
    def get_saved_search(self, search_id: int) -> Optional[Dict]:
        """Получение конкретного сохраненного поискового запроса"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM saved_searches WHERE id = ?", (search_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def update_search_usage(self, search_id: int):
        """Обновление статистики использования поискового запроса"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE saved_searches
            SET last_used = CURRENT_TIMESTAMP,
                use_count = use_count + 1
            WHERE id = ?
        """, (search_id,))
        conn.commit()
        conn.close()
    
    def delete_saved_search(self, search_id: int):
        """Удаление сохраненного поискового запроса"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM saved_searches WHERE id = ?", (search_id,))
        conn.commit()
        conn.close()
    
    def get_product_by_barcode(self, barcode: str) -> Optional[Dict]:
        """Поиск товара по штрих-коду"""
        if not barcode:
            return None
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE barcode = ? AND deleted = 0", (barcode,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def check_barcode_exists(self, barcode: str, exclude_product_id: Optional[int] = None) -> bool:
        """Проверка существования штрих-кода (для валидации уникальности)"""
        if not barcode:
            return False
        conn = self.get_connection()
        cursor = conn.cursor()
        if exclude_product_id:
            cursor.execute("SELECT COUNT(*) FROM products WHERE barcode = ? AND id != ?", 
                          (barcode, exclude_product_id))
        else:
            cursor.execute("SELECT COUNT(*) FROM products WHERE barcode = ?", (barcode,))
        count = cursor.fetchone()[0]
        conn.close()
        return count > 0

