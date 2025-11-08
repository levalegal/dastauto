from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from core.statistics import StatisticsManager
from datetime import datetime, timedelta


class ChartsWidget(QWidget):
    def __init__(self, statistics_manager: StatisticsManager, parent=None):
        super().__init__(parent)
        self.statistics_manager = statistics_manager
        self.days = 30
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        controls_layout = QHBoxLayout()
        controls_layout.addWidget(QLabel("Тип графика:"))
        
        self.chart_type_combo = QComboBox()
        self.chart_type_combo.addItems([
            "Продажи по дням",
            "Топ товаров",
            "Продажи по категориям",
            "Тренд продаж"
        ])
        self.chart_type_combo.currentIndexChanged.connect(self.update_chart)
        controls_layout.addWidget(self.chart_type_combo)
        controls_layout.addStretch()
        
        layout.addLayout(controls_layout)
        
        self.figure = Figure(figsize=(10, 6))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        self.update_chart()
    
    def set_period(self, days: int):
        self.days = days
        self.update_chart()
    
    def update_chart(self):
        chart_type = self.chart_type_combo.currentIndex()
        self.figure.clear()
        
        if chart_type == 0:
            self.draw_daily_sales()
        elif chart_type == 1:
            self.draw_top_products()
        elif chart_type == 2:
            self.draw_category_sales()
        elif chart_type == 3:
            self.draw_sales_trend()
        
        self.canvas.draw()
    
    def draw_daily_sales(self):
        daily_sales = self.statistics_manager.get_daily_sales(self.days)
        
        if not daily_sales:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'Нет данных за выбранный период',
                   horizontalalignment='center', verticalalignment='center',
                   transform=ax.transAxes, fontsize=14)
            return
        
        dates = []
        revenues = []
        quantities = []
        
        for d in daily_sales:
            try:
                date_str = d.get('date', '')
                if date_str:
                    if isinstance(date_str, str):
                        dates.append(datetime.strptime(date_str, '%Y-%m-%d').date())
                    else:
                        dates.append(date_str)
                revenues.append(float(d.get('total_revenue', 0) or 0))
                quantities.append(int(d.get('total_quantity', 0) or 0))
            except Exception:
                continue
        
        ax = self.figure.add_subplot(111)
        ax2 = ax.twinx()
        
        line1 = ax.plot(dates, revenues, 'b-', marker='o', label='Выручка', linewidth=2)
        ax.set_xlabel('Дата', fontsize=10)
        ax.set_ylabel('Выручка (руб.)', color='b', fontsize=10)
        ax.tick_params(axis='y', labelcolor='b')
        ax.grid(True, alpha=0.3)
        
        line2 = ax2.plot(dates, quantities, 'r--', marker='s', label='Количество', linewidth=2)
        ax2.set_ylabel('Количество товаров', color='r', fontsize=10)
        ax2.tick_params(axis='y', labelcolor='r')
        
        ax.set_title(f'Продажи по дням за последние {self.days if self.days < 9999 else "все время"} дней',
                    fontsize=12, fontweight='bold')
        
        ax.figure.legend([line1[0], line2[0]], ['Выручка', 'Количество'], loc='upper left')
        
        self.figure.autofmt_xdate()
    
    def draw_top_products(self):
        top_products = self.statistics_manager.get_top_products(limit=10, days=self.days)
        
        if not top_products:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'Нет данных за выбранный период',
                   horizontalalignment='center', verticalalignment='center',
                   transform=ax.transAxes, fontsize=14)
            return
        
        product_names = [p['product_name'][:20] + '...' if len(p['product_name']) > 20
                        else p['product_name'] for p in top_products]
        revenues = [p['total_revenue'] for p in top_products]
        
        ax = self.figure.add_subplot(111)
        bars = ax.barh(product_names, revenues, color='steelblue')
        ax.set_xlabel('Выручка (руб.)', fontsize=10)
        ax.set_ylabel('Товары', fontsize=10)
        ax.set_title(f'Топ-10 товаров по выручке за последние {self.days if self.days < 9999 else "все время"} дней',
                    fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        
        for i, (bar, revenue) in enumerate(zip(bars, revenues)):
            ax.text(revenue, bar.get_y() + bar.get_height()/2,
                   f'{revenue:.0f} руб.',
                   va='center', ha='left', fontsize=9)
    
    def draw_category_sales(self):
        category_stats = self.statistics_manager.get_category_statistics(self.days)
        
        if not category_stats:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'Нет данных за выбранный период',
                   horizontalalignment='center', verticalalignment='center',
                   transform=ax.transAxes, fontsize=14)
            return
        
        categories = [str(c.get('category', 'Без категории')) if c.get('category') else 'Без категории' for c in category_stats]
        revenues = [float(c.get('total_revenue', 0) or 0) for c in category_stats]
        
        ax = self.figure.add_subplot(111)
        colors = plt.cm.Set3(range(len(categories)))
        wedges, texts, autotexts = ax.pie(revenues, labels=categories, autopct='%1.1f%%',
                                          colors=colors, startangle=90)
        
        ax.set_title(f'Продажи по категориям за последние {self.days if self.days < 9999 else "все время"} дней',
                    fontsize=12, fontweight='bold')
        
        for autotext in autotexts:
            autotext.set_color('black')
            autotext.set_fontweight('bold')
    
    def draw_sales_trend(self):
        daily_sales = self.statistics_manager.get_daily_sales(self.days)
        
        if not daily_sales or len(daily_sales) < 2:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, 'Недостаточно данных для построения тренда',
                   horizontalalignment='center', verticalalignment='center',
                   transform=ax.transAxes, fontsize=14)
            return
        
        dates = []
        revenues = []
        
        for d in daily_sales:
            try:
                date_str = d.get('date', '')
                if date_str:
                    if isinstance(date_str, str):
                        dates.append(datetime.strptime(date_str, '%Y-%m-%d').date())
                    else:
                        dates.append(date_str)
                revenues.append(float(d.get('total_revenue', 0) or 0))
            except Exception:
                continue
        
        ax = self.figure.add_subplot(111)
        
        ax.plot(dates, revenues, 'b-', marker='o', label='Фактические продажи', linewidth=2)
        
        if len(revenues) >= 3:
            import numpy as np
            x = np.arange(len(revenues))
            z = np.polyfit(x, revenues, 1)
            p = np.poly1d(z)
            trend_line = p(x)
            ax.plot(dates, trend_line, 'r--', label='Тренд', linewidth=2, alpha=0.7)
        
        ax.set_xlabel('Дата', fontsize=10)
        ax.set_ylabel('Выручка (руб.)', fontsize=10)
        ax.set_title(f'Тренд продаж за последние {self.days if self.days < 9999 else "все время"} дней',
                    fontsize=12, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        self.figure.autofmt_xdate()

