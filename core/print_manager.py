from typing import List, Dict
from datetime import datetime
from core.database import Database


class PrintManager:
    def __init__(self, db: Database):
        self.db = db
    
    def generate_product_report(self, products: List[Dict]) -> str:
        report = f"""
ОТЧЕТ О ТОВАРАХ
Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}
Всего товаров: {len(products)}

"""
        report += "=" * 80 + "\n"
        report += f"{'ID':<5} {'Название':<30} {'Цена':<10} {'Кол-во':<10} {'Категория':<20}\n"
        report += "=" * 80 + "\n"
        
        total_value = 0
        for product in products:
            report += f"{product['id']:<5} {product['name'][:30]:<30} {product['price']:>10.2f} {product['quantity']:>10} {product.get('category', '')[:20]:<20}\n"
            total_value += product['price'] * product['quantity']
        
        report += "=" * 80 + "\n"
        report += f"\nОбщая стоимость остатков: {total_value:.2f} руб.\n"
        
        return report
    
    def generate_purchase_report(self, purchases: List[Dict], start_date: str = None, end_date: str = None) -> str:
        report = f"""
ОТЧЕТ О ПРОДАЖАХ
"""
        if start_date and end_date:
            report += f"Период: {start_date} - {end_date}\n"
        report += f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
        report += f"Всего покупок: {len(purchases)}\n\n"
        
        report += "=" * 100 + "\n"
        report += f"{'Дата':<12} {'Товар':<30} {'Кол-во':<8} {'Цена':<10} {'Сумма':<12} {'Клиент':<20}\n"
        report += "=" * 100 + "\n"
        
        total_revenue = 0
        for purchase in purchases:
            date_str = purchase.get('purchase_date', '')
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime('%d.%m.%Y')
                except:
                    pass
            
            product_name = purchase.get('product_name', '')[:30]
            quantity = purchase['quantity']
            price = purchase['price']
            total = quantity * price
            total_revenue += total
            customer = purchase.get('customer_name', '')[:20]
            
            report += f"{date_str:<12} {product_name:<30} {quantity:>8} {price:>10.2f} {total:>12.2f} {customer:<20}\n"
        
        report += "=" * 100 + "\n"
        report += f"\nОбщая выручка: {total_revenue:.2f} руб.\n"
        report += f"Средний чек: {total_revenue / len(purchases) if purchases else 0:.2f} руб.\n"
        
        return report
    
    def generate_product_label(self, product: Dict) -> str:
        label = f"""
{'=' * 40}
{'ТОВАР':^40}
{'=' * 40}
{product['name']:^40}
{'=' * 40}
Цена: {product['price']:.2f} руб.
Количество: {product['quantity']} шт.
Категория: {product.get('category', 'Не указана')}
{'=' * 40}
"""
        return label
    
    def generate_labels_batch(self, products: List[Dict]) -> str:
        labels = ""
        for product in products:
            labels += self.generate_product_label(product)
            labels += "\n" * 2
        return labels
    
    def generate_receipt(self, purchases: List[Dict], customer_name: str = "", receipt_number: int = None) -> str:
        """Генерация чека для покупок"""
        if receipt_number is None:
            receipt_number = int(datetime.now().timestamp())
        
        receipt = f"""
{'=' * 50}
{'ЧЕК':^50}
{'=' * 50}
Номер чека: {receipt_number}
Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}
{'=' * 50}

"""
        total = 0.0
        
        for purchase in purchases:
            product_name = purchase.get('product_name', 'Неизвестный товар')
            quantity = purchase['quantity']
            price = purchase['price']
            subtotal = quantity * price
            total += subtotal
            
            receipt += f"{product_name[:30]:<30}\n"
            receipt += f"  {quantity} x {price:.2f} = {subtotal:.2f} руб.\n\n"
        
        receipt += f"{'=' * 50}\n"
        receipt += f"{'ИТОГО:':<40} {total:.2f} руб.\n"
        receipt += f"{'=' * 50}\n"
        
        if customer_name:
            receipt += f"\nКлиент: {customer_name}\n"
        
        receipt += f"\nСпасибо за покупку!\n"
        receipt += f"{'=' * 50}\n"
        
        return receipt
    
    def generate_invoice(self, purchases: List[Dict], customer_name: str = "",
                        invoice_number: int = None, customer_address: str = "",
                        seller_name: str = "Мойдодыр", seller_address: str = "",
                        seller_inn: str = "") -> str:
        """Генерация накладной для покупок"""
        if invoice_number is None:
            invoice_number = int(datetime.now().timestamp())
        
        invoice = f"""
{'=' * 70}
{'НАКЛАДНАЯ':^70}
{'=' * 70}
Номер накладной: {invoice_number}
Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}
{'=' * 70}

ПРОДАВЕЦ:
{seller_name}
"""
        if seller_address:
            invoice += f"Адрес: {seller_address}\n"
        if seller_inn:
            invoice += f"ИНН: {seller_inn}\n"
        
        invoice += f"\nПОКУПАТЕЛЬ:\n"
        if customer_name:
            invoice += f"Название: {customer_name}\n"
        if customer_address:
            invoice += f"Адрес: {customer_address}\n"
        
        invoice += f"\n{'=' * 70}\n"
        invoice += f"{'№':<5} {'Товар':<30} {'Кол-во':<10} {'Цена':<12} {'Сумма':<12}\n"
        invoice += f"{'=' * 70}\n"
        
        total = 0.0
        for idx, purchase in enumerate(purchases, 1):
            product_name = purchase.get('product_name', 'Неизвестный товар')
            quantity = purchase['quantity']
            price = purchase['price']
            subtotal = quantity * price
            total += subtotal
            
            invoice += f"{idx:<5} {product_name[:28]:<30} {quantity:<10} {price:<12.2f} {subtotal:<12.2f}\n"
        
        invoice += f"{'=' * 70}\n"
        invoice += f"{'ИТОГО:':<57} {total:.2f} руб.\n"
        invoice += f"{'=' * 70}\n"
        
        invoice += f"\nПодпись продавца: _______________   Подпись покупателя: _______________\n"
        invoice += f"\nДата: {datetime.now().strftime('%d.%m.%Y')}\n"
        
        return invoice

