import csv
import os
from datetime import datetime
from typing import List, Dict, Optional
from core.database import Database


class ExportManager:
    def __init__(self, db: Database, include_deleted: bool = False):
        self.db = db
        self.include_deleted = include_deleted
    
    def export_products_to_csv(self, file_path: str) -> bool:
        try:
            products = self.db.get_all_products(include_deleted=self.include_deleted)
            
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                fieldnames = ['ID', 'Название', 'Описание', 'Цена', 'Количество', 'Мин. количество', 'Категория', 'Поставщик', 'Штрих-код', 'Дата создания', 'Дата обновления']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for product in products:
                    supplier_name = ''
                    if product.get('supplier_id'):
                        supplier = self.db.get_supplier(product['supplier_id'])
                        if supplier:
                            supplier_name = supplier.get('name', '')
                    
                    writer.writerow({
                        'ID': product['id'],
                        'Название': product['name'],
                        'Описание': product.get('description', ''),
                        'Цена': product['price'],
                        'Количество': product['quantity'],
                        'Мин. количество': product.get('min_quantity', 0),
                        'Категория': product.get('category', ''),
                        'Поставщик': supplier_name,
                        'Штрих-код': product.get('barcode', ''),
                        'Дата создания': product.get('created_at', ''),
                        'Дата обновления': product.get('updated_at', '')
                    })
            
            return True
        except Exception as e:
            raise Exception(f"Ошибка при экспорте товаров: {str(e)}")
    
    def export_purchases_to_csv(self, file_path: str, limit: int = None) -> bool:
        try:
            purchases = self.db.get_purchase_history(limit or 10000)
            
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                fieldnames = ['ID', 'Товар', 'Категория', 'Количество', 'Цена', 'Клиент', 'Дата покупки']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for purchase in purchases:
                    writer.writerow({
                        'ID': purchase['id'],
                        'Товар': purchase.get('product_name', ''),
                        'Категория': purchase.get('category', ''),
                        'Количество': purchase['quantity'],
                        'Цена': purchase['price'],
                        'Клиент': purchase.get('customer_name', ''),
                        'Дата покупки': purchase.get('purchase_date', '')
                    })
            
            return True
        except Exception as e:
            raise Exception(f"Ошибка при экспорте покупок: {str(e)}")
    
    def export_all_to_csv(self, directory: str) -> Dict[str, str]:
        if not os.path.exists(directory):
            os.makedirs(directory)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        products_file = os.path.join(directory, f"products_{timestamp}.csv")
        purchases_file = os.path.join(directory, f"purchases_{timestamp}.csv")
        
        self.export_products_to_csv(products_file)
        self.export_purchases_to_csv(purchases_file)
        
        return {
            'products': products_file,
            'purchases': purchases_file
        }
    
    def export_report_to_pdf(self, file_path: str, report_type: str = "products",
                            products: Optional[List[Dict]] = None,
                            purchases: Optional[List[Dict]] = None,
                            statistics: Optional[Dict] = None,
                            start_date: Optional[str] = None,
                            end_date: Optional[str] = None) -> bool:
        """Экспорт отчета в PDF формат"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import cm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT
            
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            

            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            if report_type == "products":
                title = Paragraph("ОТЧЕТ О ТОВАРАХ", title_style)
                story.append(title)
                
                if products is None:
                    products = self.db.get_all_products(include_deleted=self.include_deleted)
                

                info_text = f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}<br/>"
                info_text += f"Всего товаров: {len(products)}"
                story.append(Paragraph(info_text, styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
                

                data = [['ID', 'Название', 'Цена', 'Кол-во', 'Категория']]
                total_value = 0
                for product in products:
                    data.append([
                        str(product['id']),
                        product['name'][:40],
                        f"{product['price']:.2f}",
                        str(product['quantity']),
                        product.get('category', '')[:30] or 'Не указана'
                    ])
                    total_value += product['price'] * product['quantity']
                
                table = Table(data, colWidths=[1*cm, 7*cm, 2.5*cm, 2*cm, 4*cm])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (2, 1), (3, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                story.append(table)
                story.append(Spacer(1, 0.5*cm))
                

                summary_text = f"<b>Общая стоимость остатков: {total_value:.2f} руб.</b>"
                story.append(Paragraph(summary_text, styles['Normal']))
                
            elif report_type == "purchases":
                title = Paragraph("ОТЧЕТ О ПРОДАЖАХ", title_style)
                story.append(title)
                
                if purchases is None:
                    purchases = self.db.get_purchase_history(limit=10000)
                

                info_text = f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}<br/>"
                if start_date and end_date:
                    info_text += f"Период: {start_date} - {end_date}<br/>"
                info_text += f"Всего покупок: {len(purchases)}"
                story.append(Paragraph(info_text, styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
                

                data = [['Дата', 'Товар', 'Кол-во', 'Цена', 'Сумма', 'Клиент']]
                total_revenue = 0
                for purchase in purchases:
                    date_str = purchase.get('purchase_date', '')
                    if date_str:
                        try:
                            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                            date_str = dt.strftime('%d.%m.%Y')
                        except:
                            pass
                    
                    quantity = purchase['quantity']
                    price = purchase['price']
                    total = quantity * price
                    total_revenue += total
                    
                    data.append([
                        date_str,
                        purchase.get('product_name', '')[:30],
                        str(quantity),
                        f"{price:.2f}",
                        f"{total:.2f}",
                        purchase.get('customer_name', '')[:20] or 'Не указан'
                    ])
                
                table = Table(data, colWidths=[2.5*cm, 5*cm, 1.5*cm, 2*cm, 2.5*cm, 3*cm])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (2, 1), (4, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                story.append(table)
                story.append(Spacer(1, 0.5*cm))
                

                avg_check = total_revenue / len(purchases) if purchases else 0
                summary_text = f"<b>Общая выручка: {total_revenue:.2f} руб.</b><br/>"
                summary_text += f"<b>Средний чек: {avg_check:.2f} руб.</b>"
                story.append(Paragraph(summary_text, styles['Normal']))
                
            elif report_type == "statistics" and statistics:
                title = Paragraph("СТАТИСТИЧЕСКИЙ ОТЧЕТ", title_style)
                story.append(title)
                
                info_text = f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
                if start_date and end_date:
                    info_text += f"<br/>Период: {start_date} - {end_date}"
                story.append(Paragraph(info_text, styles['Normal']))
                story.append(Spacer(1, 0.5*cm))
                

                stats_data = [
                    ['Показатель', 'Значение'],
                    ['Всего товаров', str(statistics.get('total_products', 0))],
                    ['Общее количество на складе', str(statistics.get('total_stock', 0))],
                    ['Общая стоимость остатков', f"{statistics.get('total_stock_value', 0):.2f} руб."],
                    ['Всего покупок', str(statistics.get('total_purchases', 0))],
                    ['Общая выручка', f"{statistics.get('total_revenue', 0):.2f} руб."],
                ]
                
                if 'total_revenue' in statistics and 'total_purchases' in statistics:
                    if statistics['total_purchases'] > 0:
                        avg_check = statistics['total_revenue'] / statistics['total_purchases']
                        stats_data.append(['Средний чек', f"{avg_check:.2f} руб."])
                
                table = Table(stats_data, colWidths=[8*cm, 8*cm])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                story.append(table)
            
            doc.build(story)
            return True
        except ImportError:
            raise Exception("Библиотека reportlab не установлена. Установите её командой: pip install reportlab")
        except Exception as e:
            raise Exception(f"Ошибка при экспорте в PDF: {str(e)}")

