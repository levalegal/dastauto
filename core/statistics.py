from datetime import datetime, timedelta
from typing import List, Dict, Optional
from core.database import Database
import numpy as np


class StatisticsManager:
    def __init__(self, db: Database):
        self.db = db
    
    def get_sales_period(self, days: int = 30) -> Dict:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if days >= 9999:
            cursor.execute("""
                SELECT COUNT(*) as total_purchases,
                       COALESCE(SUM(quantity), 0) as total_quantity,
                       COALESCE(SUM(quantity * price), 0) as total_revenue,
                       COALESCE(AVG(quantity * price), 0) as avg_check
                FROM purchases
            """)
        else:
            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            cursor.execute("""
                SELECT COUNT(*) as total_purchases,
                       COALESCE(SUM(quantity), 0) as total_quantity,
                       COALESCE(SUM(quantity * price), 0) as total_revenue,
                       COALESCE(AVG(quantity * price), 0) as avg_check
                FROM purchases
                WHERE DATE(purchase_date) >= ?
            """, (start_date,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'total_purchases': result[0] or 0,
                'total_quantity': result[1] or 0,
                'total_revenue': result[2] or 0.0,
                'avg_check': result[3] or 0.0
            }
        return {
            'total_purchases': 0,
            'total_quantity': 0,
            'total_revenue': 0.0,
            'avg_check': 0.0
        }
    
    def get_top_products(self, limit: int = 10, days: int = 30) -> List[Dict]:
        import sqlite3
        conn = self.db.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if days >= 9999:
            cursor.execute("""
                SELECT p.product_id,
                       pr.name as product_name,
                       COALESCE(SUM(p.quantity), 0) as total_quantity,
                       COALESCE(SUM(p.quantity * p.price), 0) as total_revenue,
                       COUNT(*) as purchase_count
                FROM purchases p
                JOIN products pr ON p.product_id = pr.id
                GROUP BY p.product_id, pr.name
                ORDER BY total_quantity DESC
                LIMIT ?
            """, (limit,))
        else:
            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            cursor.execute("""
                SELECT p.product_id,
                       pr.name as product_name,
                       COALESCE(SUM(p.quantity), 0) as total_quantity,
                       COALESCE(SUM(p.quantity * p.price), 0) as total_revenue,
                       COUNT(*) as purchase_count
                FROM purchases p
                JOIN products pr ON p.product_id = pr.id
                WHERE DATE(p.purchase_date) >= ?
                GROUP BY p.product_id, pr.name
                ORDER BY total_quantity DESC
                LIMIT ?
            """, (start_date, limit))
        
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products
    
    def get_category_statistics(self, days: int = 30) -> List[Dict]:
        import sqlite3
        conn = self.db.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if days >= 9999:
            cursor.execute("""
                SELECT pr.category,
                       COALESCE(SUM(p.quantity), 0) as total_quantity,
                       COALESCE(SUM(p.quantity * p.price), 0) as total_revenue,
                       COUNT(DISTINCT p.product_id) as product_count
                FROM purchases p
                JOIN products pr ON p.product_id = pr.id
                WHERE pr.category IS NOT NULL AND pr.category != ''
                GROUP BY pr.category
                ORDER BY total_revenue DESC
            """)
        else:
            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            cursor.execute("""
                SELECT pr.category,
                       COALESCE(SUM(p.quantity), 0) as total_quantity,
                       COALESCE(SUM(p.quantity * p.price), 0) as total_revenue,
                       COUNT(DISTINCT p.product_id) as product_count
                FROM purchases p
                JOIN products pr ON p.product_id = pr.id
                WHERE DATE(p.purchase_date) >= ? AND pr.category IS NOT NULL AND pr.category != ''
                GROUP BY pr.category
                ORDER BY total_revenue DESC
            """, (start_date,))
        
        categories = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return categories
    
    def get_daily_sales(self, days: int = 30) -> List[Dict]:
        import sqlite3
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if days >= 9999:
            cursor.execute("""
                SELECT DATE(purchase_date) as date,
                       COALESCE(SUM(quantity * price), 0) as total_revenue,
                       COALESCE(SUM(quantity), 0) as total_quantity,
                       COUNT(*) as purchase_count
                FROM purchases
                GROUP BY DATE(purchase_date)
                ORDER BY date ASC
            """)
        else:
            start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            cursor.execute("""
                SELECT DATE(purchase_date) as date,
                       COALESCE(SUM(quantity * price), 0) as total_revenue,
                       COALESCE(SUM(quantity), 0) as total_quantity,
                       COUNT(*) as purchase_count
                FROM purchases
                WHERE DATE(purchase_date) >= ?
                GROUP BY DATE(purchase_date)
                ORDER BY date ASC
            """, (start_date,))
        
        results = cursor.fetchall()
        conn.close()
        
        daily_sales = []
        for row in results:
            daily_sales.append({
                'date': row[0],
                'total_revenue': float(row[1] or 0),
                'total_quantity': int(row[2] or 0),
                'purchase_count': int(row[3] or 0)
            })
        
        return daily_sales
    
    def get_sales_summary(self) -> Dict:
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_products,
                COALESCE(SUM(quantity), 0) as total_stock,
                COALESCE(SUM(quantity * price), 0) as total_stock_value
            FROM products
        """)
        
        result = cursor.fetchone()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_purchases,
                COALESCE(SUM(quantity * price), 0) as total_revenue
            FROM purchases
        """)
        
        purchase_result = cursor.fetchone()
        conn.close()
        
        return {
            'total_products': result[0] or 0,
            'total_stock': result[1] or 0,
            'total_stock_value': result[2] or 0.0,
            'total_purchases': purchase_result[0] or 0 if purchase_result else 0,
            'total_revenue': purchase_result[1] or 0.0 if purchase_result else 0.0
        }
    
    def forecast_sales(self, days: int = 30, method: str = "linear") -> Dict:
        """
        Прогнозирование продаж на указанное количество дней
        method: "linear" - линейная регрессия, "average" - среднее значение, "trend" - тренд
        """
        try:

            historical_data = self.get_daily_sales(days=90)
            
            if len(historical_data) < 7:

                return {
                    'forecast': [],
                    'total_forecasted_revenue': 0.0,
                    'average_daily_revenue': 0.0,
                    'method': method,
                    'confidence': 'low'
                }
            

            revenues = [item['total_revenue'] for item in historical_data]
            dates = [datetime.strptime(item['date'], '%Y-%m-%d') for item in historical_data]
            
            if method == "linear":

                x = np.array(range(len(revenues)))
                y = np.array(revenues)
                

                mask = y > 0
                if mask.sum() < 3:
                    method = "average"
                else:
                    x = x[mask]
                    y = y[mask]
                    if len(x) > 1:
                        z = np.polyfit(x, y, 1)
                        p = np.poly1d(z)
                        
                        forecast = []
                        last_date = dates[-1]
                        total_forecasted = 0.0
                        
                        for i in range(1, days + 1):
                            forecast_date = last_date + timedelta(days=i)
                            predicted_revenue = max(0, p(len(revenues) + i - 1))
                            forecast.append({
                                'date': forecast_date.strftime('%Y-%m-%d'),
                                'predicted_revenue': predicted_revenue
                            })
                            total_forecasted += predicted_revenue
                        
                        avg_revenue = np.mean([r for r in revenues if r > 0])
                        confidence = 'high' if len(x) > 14 else 'medium' if len(x) > 7 else 'low'
                        
                        return {
                            'forecast': forecast,
                            'total_forecasted_revenue': total_forecasted,
                            'average_daily_revenue': avg_revenue,
                            'method': method,
                            'confidence': confidence,
                            'trend': 'increasing' if z[0] > 0 else 'decreasing' if z[0] < 0 else 'stable'
                        }
            
            if method == "average" or method == "trend":

                recent_revenues = revenues[-30:] if len(revenues) >= 30 else revenues
                recent_revenues = [r for r in recent_revenues if r > 0]
                
                if not recent_revenues:
                    return {
                        'forecast': [],
                        'total_forecasted_revenue': 0.0,
                        'average_daily_revenue': 0.0,
                        'method': method,
                        'confidence': 'low'
                    }
                
                avg_revenue = np.mean(recent_revenues)
                
                if method == "trend":

                    if len(recent_revenues) >= 7:
                        first_half = np.mean(recent_revenues[:len(recent_revenues)//2])
                        second_half = np.mean(recent_revenues[len(recent_revenues)//2:])
                        trend_factor = (second_half - first_half) / first_half if first_half > 0 else 0
                        trend_factor = max(-0.5, min(0.5, trend_factor))
                    else:
                        trend_factor = 0
                else:
                    trend_factor = 0
                
                forecast = []
                last_date = dates[-1]
                total_forecasted = 0.0
                
                for i in range(1, days + 1):
                    forecast_date = last_date + timedelta(days=i)

                    predicted_revenue = avg_revenue * (1 + trend_factor * (i / days))
                    predicted_revenue = max(0, predicted_revenue)
                    forecast.append({
                        'date': forecast_date.strftime('%Y-%m-%d'),
                        'predicted_revenue': predicted_revenue
                    })
                    total_forecasted += predicted_revenue
                
                confidence = 'high' if len(recent_revenues) > 14 else 'medium' if len(recent_revenues) > 7 else 'low'
                trend = 'increasing' if trend_factor > 0.05 else 'decreasing' if trend_factor < -0.05 else 'stable'
                
                return {
                    'forecast': forecast,
                    'total_forecasted_revenue': total_forecasted,
                    'average_daily_revenue': avg_revenue,
                    'method': method,
                    'confidence': confidence,
                    'trend': trend
                }
            
        except Exception as e:

            return {
                'forecast': [],
                'total_forecasted_revenue': 0.0,
                'average_daily_revenue': 0.0,
                'method': method,
                'confidence': 'low',
                'error': str(e)
            }
        
        return {
            'forecast': [],
            'total_forecasted_revenue': 0.0,
            'average_daily_revenue': 0.0,
            'method': method,
            'confidence': 'low'
        }

