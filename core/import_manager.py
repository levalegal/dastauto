import csv
import os
from typing import List, Dict, Tuple
from core.database import Database


class ImportManager:
    def __init__(self, db: Database):
        self.db = db
    
    def validate_csv_file(self, file_path: str) -> Tuple[bool, List[str]]:
        errors = []
        if not os.path.exists(file_path):
            errors.append(f"Файл не найден: {file_path}")
            return False, errors
        
        if not file_path.lower().endswith('.csv'):
            errors.append("Файл должен иметь расширение .csv")
            return False, errors
        
        return True, errors
    
    def parse_csv_products(self, file_path: str) -> Tuple[List[Dict], List[str]]:
        errors = []
        products = []
        
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                
                required_fields = ['Название', 'Цена']
                header = reader.fieldnames
                
                if not header:
                    errors.append("Файл не содержит заголовков")
                    return products, errors
                
                missing_fields = [field for field in required_fields if field not in header]
                if missing_fields:
                    errors.append(f"Отсутствуют обязательные поля: {', '.join(missing_fields)}")
                    return products, errors
                
                for row_num, row in enumerate(reader, start=2):
                    try:
                        name = row.get('Название', '').strip()
                        if not name:
                            errors.append(f"Строка {row_num}: отсутствует название товара")
                            continue
                        
                        try:
                            price = float(row.get('Цена', '0').replace(',', '.'))
                            if price <= 0:
                                errors.append(f"Строка {row_num}: цена должна быть больше нуля")
                                continue
                        except ValueError:
                            errors.append(f"Строка {row_num}: неверный формат цены")
                            continue
                        
                        description = row.get('Описание', '').strip()
                        
                        try:
                            quantity = int(row.get('Количество', '0'))
                            if quantity < 0:
                                quantity = 0
                        except ValueError:
                            quantity = 0
                        
                        try:
                            min_quantity = int(row.get('Мин. количество', '0'))
                            if min_quantity < 0:
                                min_quantity = 0
                        except ValueError:
                            min_quantity = 0
                        
                        category = row.get('Категория', '').strip()
                        
                        products.append({
                            'name': name,
                            'description': description,
                            'price': price,
                            'quantity': quantity,
                            'min_quantity': min_quantity,
                            'category': category
                        })
                    
                    except Exception as e:
                        errors.append(f"Строка {row_num}: ошибка обработки - {str(e)}")
        
        except UnicodeDecodeError:
            errors.append("Ошибка кодировки файла. Используйте UTF-8")
        except Exception as e:
            errors.append(f"Ошибка чтения файла: {str(e)}")
        
        return products, errors
    
    def import_products(self, products: List[Dict], skip_errors: bool = True) -> Tuple[int, List[str]]:
        imported = 0
        errors = []
        
        for product in products:
            try:
                self.db.add_product(
                    product['name'],
                    product['description'],
                    product['price'],
                    product['quantity'],
                    product['category'],
                    product['min_quantity']
                )
                imported += 1
            except Exception as e:
                error_msg = f"Товар '{product['name']}': {str(e)}"
                errors.append(error_msg)
                if not skip_errors:
                    break
        
        return imported, errors

