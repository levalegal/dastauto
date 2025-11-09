from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QGroupBox,
                             QComboBox, QDateEdit, QMessageBox, QTabWidget, QWidget)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from core.statistics import StatisticsManager
from ui.charts_widget import ChartsWidget
from datetime import datetime, timedelta


class StatisticsWindow(QDialog):
    def __init__(self, statistics_manager: StatisticsManager, parent=None):
        super().__init__(parent)
        self.statistics_manager = statistics_manager
        self.init_ui()
        self.load_summary()
    
    def init_ui(self):
        self.setWindowTitle("📊 Статистика и отчеты")
        self.setModal(False)
        self.setGeometry(100, 100, 1400, 800)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title = QLabel("📊 Статистика и отчеты")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #0f172a;
            padding: 15px 0;
            letter-spacing: -0.5px;
        """)
        layout.addWidget(title)
        
        period_group = QGroupBox("📅 Период")
        period_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        period_layout = QHBoxLayout()
        
        self.period_combo = QComboBox()
        self.period_combo.addItems(["7 дней", "30 дней", "90 дней", "Все время"])
        self.period_combo.currentIndexChanged.connect(self.change_period)
        self.period_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
                min-width: 150px;
            }
        """)
        period_label = QLabel("📅 Период:")
        period_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #475569;")
        period_layout.addWidget(period_label)
        period_layout.addWidget(self.period_combo)
        period_layout.addStretch()
        
        period_group.setLayout(period_layout)
        layout.addWidget(period_group)
        
        summary_group = QGroupBox("📈 Общая статистика")
        summary_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        summary_layout = QVBoxLayout()
        
        self.summary_label = QLabel()
        self.summary_label.setStyleSheet("""
            font-size: 13px;
            padding: 15px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #f8fafc, stop:1 #f1f5f9);
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            color: #0f172a;
        """)
        summary_layout.addWidget(self.summary_label)
        
        summary_group.setLayout(summary_layout)
        layout.addWidget(summary_group)
        
        tabs_layout = QHBoxLayout()
        
        top_products_group = QGroupBox("🏆 Топ товаров")
        top_products_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        top_products_layout = QVBoxLayout()
        
        self.top_products_table = QTableWidget()
        self.top_products_table.setColumnCount(5)
        self.top_products_table.setHorizontalHeaderLabels([
            "📦 Товар", "📊 Кол-во продано", "💰 Выручка", "🛒 Покупок", "💵 Средний чек"
        ])
        self.top_products_table.horizontalHeader().setStretchLastSection(True)
        self.top_products_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.top_products_table.setShowGrid(False)
        self.top_products_table.verticalHeader().setVisible(False)
        self.top_products_table.setAlternatingRowColors(True)
        self.top_products_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
                gridline-color: transparent;
            }
            QTableWidget::item {
                border-bottom: 1px solid #e2e8f0;
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #ede9fe;
                color: #6366f1;
            }
            QTableWidget::item:hover {
                background-color: #f8fafc;
            }
        """)
        top_products_layout.addWidget(self.top_products_table)
        
        top_products_group.setLayout(top_products_layout)
        tabs_layout.addWidget(top_products_group)
        
        categories_group = QGroupBox("🏷️ Статистика по категориям")
        categories_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        categories_layout = QVBoxLayout()
        
        self.categories_table = QTableWidget()
        self.categories_table.setColumnCount(4)
        self.categories_table.setHorizontalHeaderLabels([
            "🏷️ Категория", "📊 Кол-во продано", "💰 Выручка", "📦 Товаров"
        ])
        self.categories_table.horizontalHeader().setStretchLastSection(True)
        self.categories_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.categories_table.setShowGrid(False)
        self.categories_table.verticalHeader().setVisible(False)
        self.categories_table.setAlternatingRowColors(True)
        self.categories_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
                gridline-color: transparent;
            }
            QTableWidget::item {
                border-bottom: 1px solid #e2e8f0;
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #ede9fe;
                color: #6366f1;
            }
            QTableWidget::item:hover {
                background-color: #f8fafc;
            }
        """)
        categories_layout.addWidget(self.categories_table)
        
        categories_group.setLayout(categories_layout)
        tabs_layout.addWidget(categories_group)
        
        stats_tab = QWidget()
        stats_layout = QVBoxLayout()
        stats_tab.setLayout(stats_layout)
        stats_layout.addLayout(tabs_layout)
        
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background: white;
            }
            QTabBar::tab {
                background: #f1f5f9;
                color: #475569;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QTabBar::tab:selected {
                background: #6366f1;
                color: white;
            }
            QTabBar::tab:hover:!selected {
                background: #e2e8f0;
            }
        """)
        self.tabs.addTab(stats_tab, "📊 Таблицы")
        
        charts_tab = QWidget()
        charts_layout = QVBoxLayout()
        charts_tab.setLayout(charts_layout)
        
        self.charts_widget = ChartsWidget(self.statistics_manager)
        charts_layout.addWidget(self.charts_widget)
        
        self.tabs.addTab(charts_tab, "📈 Графики")
        

        forecast_tab = QWidget()
        forecast_layout = QVBoxLayout()
        forecast_tab.setLayout(forecast_layout)
        
        forecast_config_group = QGroupBox("🔮 Настройки прогноза")
        forecast_config_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        forecast_config_layout = QHBoxLayout()
        
        period_label = QLabel("📅 Период прогноза:")
        period_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #475569;")
        forecast_config_layout.addWidget(period_label)
        self.forecast_days_combo = QComboBox()
        self.forecast_days_combo.addItems(["7 дней", "14 дней", "30 дней", "60 дней", "90 дней"])
        self.forecast_days_combo.setCurrentIndex(2)
        self.forecast_days_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        forecast_config_layout.addWidget(self.forecast_days_combo)
        
        method_label = QLabel("🔬 Метод:")
        method_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #475569;")
        forecast_config_layout.addWidget(method_label)
        self.forecast_method_combo = QComboBox()
        self.forecast_method_combo.addItems(["Линейная регрессия", "Среднее значение", "Тренд"])
        self.forecast_method_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        forecast_config_layout.addWidget(self.forecast_method_combo)
        
        forecast_btn = QPushButton("🔮 Рассчитать прогноз")
        forecast_btn.clicked.connect(self.calculate_forecast)
        forecast_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #8b5cf6, stop:1 #7c3aed);
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #a78bfa, stop:1 #8b5cf6);
            }
        """)
        forecast_config_layout.addWidget(forecast_btn)
        
        forecast_config_layout.addStretch()
        forecast_config_group.setLayout(forecast_config_layout)
        forecast_layout.addWidget(forecast_config_group)
        
        self.forecast_table = QTableWidget()
        self.forecast_table.setColumnCount(2)
        self.forecast_table.setHorizontalHeaderLabels(["📅 Дата", "💰 Прогнозируемая выручка"])
        self.forecast_table.horizontalHeader().setStretchLastSection(True)
        self.forecast_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.forecast_table.setShowGrid(False)
        self.forecast_table.verticalHeader().setVisible(False)
        self.forecast_table.setAlternatingRowColors(True)
        self.forecast_table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
                gridline-color: transparent;
            }
            QTableWidget::item {
                border-bottom: 1px solid #e2e8f0;
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #ede9fe;
                color: #6366f1;
            }
            QTableWidget::item:hover {
                background-color: #f8fafc;
            }
        """)
        forecast_layout.addWidget(self.forecast_table)
        
        self.forecast_summary_label = QLabel()
        self.forecast_summary_label.setStyleSheet("""
            font-size: 13px;
            padding: 15px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #f8fafc, stop:1 #f1f5f9);
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            color: #0f172a;
        """)
        forecast_layout.addWidget(self.forecast_summary_label)
        
        self.tabs.addTab(forecast_tab, "🔮 Прогнозирование")
        
        layout.addWidget(self.tabs)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        refresh_btn = QPushButton("🔄 Обновить")
        refresh_btn.clicked.connect(self.refresh_statistics)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #475569;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
            }
        """)
        buttons_layout.addWidget(refresh_btn)
        
        close_btn = QPushButton("✔️ Закрыть")
        close_btn.clicked.connect(self.close)
        close_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
                min-width: 120px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #818cf8, stop:1 #6366f1);
            }
        """)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def get_days(self) -> int:
        period_map = {0: 7, 1: 30, 2: 90, 3: 9999}
        return period_map.get(self.period_combo.currentIndex(), 30)
    
    def change_period(self):
        self.refresh_statistics()
    
    def load_summary(self):
        summary = self.statistics_manager.get_sales_summary()
        summary_text = f"""
        <b>Общая статистика:</b><br>
        Всего товаров: {summary['total_products']}<br>
        Общий остаток на складе: {summary['total_stock']}<br>
        Стоимость остатков: {summary['total_stock_value']:.2f} руб.<br>
        Всего покупок: {summary['total_purchases']}<br>
        Общая выручка: {summary['total_revenue']:.2f} руб.
        """
        self.summary_label.setText(summary_text)
        self.refresh_statistics()
    
    def refresh_statistics(self):
        days = self.get_days()
        
        period_stats = self.statistics_manager.get_sales_period(days)
        period_text = f"""
        <b>Статистика за период ({days if days < 9999 else 'все время'} дней):</b><br>
        Покупок: {period_stats['total_purchases']}<br>
        Товаров продано: {period_stats['total_quantity']}<br>
        Выручка: {period_stats['total_revenue']:.2f} руб.<br>
        Средний чек: {period_stats['avg_check']:.2f} руб.
        """
        summary_text = self.summary_label.text()
        if '<b>Статистика за период' in summary_text:
            summary_text = summary_text.split('<b>Статистика за период')[0]
        self.summary_label.setText(summary_text + period_text)
        
        top_products = self.statistics_manager.get_top_products(limit=10, days=days)
        self.top_products_table.setRowCount(len(top_products))
        
        from PyQt5.QtGui import QColor, QBrush, QFont
        
        for row, product in enumerate(top_products):
            name_item = QTableWidgetItem(product['product_name'])
            name_item.setFont(QFont("Segoe UI", 10, QFont.Medium))
            self.top_products_table.setItem(row, 0, name_item)
            
            qty_item = QTableWidgetItem(str(product['total_quantity']))
            qty_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            qty_item.setFont(QFont("Segoe UI", 10))
            self.top_products_table.setItem(row, 1, qty_item)
            
            revenue_item = QTableWidgetItem(f"{product['total_revenue']:,.2f} ₽".replace(',', ' '))
            revenue_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            revenue_item.setFont(QFont("Segoe UI", 10, QFont.SemiBold))
            revenue_item.setForeground(QBrush(QColor("#059669")))
            self.top_products_table.setItem(row, 2, revenue_item)
            
            count_item = QTableWidgetItem(str(product['purchase_count']))
            count_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            count_item.setFont(QFont("Segoe UI", 10))
            self.top_products_table.setItem(row, 3, count_item)
            
            avg_check = product['total_revenue'] / product['purchase_count'] if product['purchase_count'] > 0 else 0
            avg_item = QTableWidgetItem(f"{avg_check:,.2f} ₽".replace(',', ' '))
            avg_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            avg_item.setFont(QFont("Segoe UI", 10))
            avg_item.setForeground(QBrush(QColor("#6366f1")))
            self.top_products_table.setItem(row, 4, avg_item)
        
        self.top_products_table.resizeColumnsToContents()
        
        category_stats = self.statistics_manager.get_category_statistics(days)
        self.categories_table.setRowCount(len(category_stats))
        
        from PyQt5.QtGui import QColor, QBrush, QFont
        
        for row, category in enumerate(category_stats):
            cat_item = QTableWidgetItem(category['category'] or '—')
            cat_item.setFont(QFont("Segoe UI", 10, QFont.Medium))
            cat_item.setForeground(QBrush(QColor("#6366f1")))
            self.categories_table.setItem(row, 0, cat_item)
            
            qty_item = QTableWidgetItem(str(category['total_quantity']))
            qty_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            qty_item.setFont(QFont("Segoe UI", 10))
            self.categories_table.setItem(row, 1, qty_item)
            
            revenue_item = QTableWidgetItem(f"{category['total_revenue']:,.2f} ₽".replace(',', ' '))
            revenue_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            revenue_item.setFont(QFont("Segoe UI", 10, QFont.SemiBold))
            revenue_item.setForeground(QBrush(QColor("#059669")))
            self.categories_table.setItem(row, 2, revenue_item)
            
            count_item = QTableWidgetItem(str(category['product_count']))
            count_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            count_item.setFont(QFont("Segoe UI", 10))
            self.categories_table.setItem(row, 3, count_item)
        
        self.categories_table.resizeColumnsToContents()
        
        if hasattr(self, 'charts_widget'):
            self.charts_widget.set_period(days)
            self.charts_widget.update_chart()
    
    def update_charts_period(self):
        days = self.get_days()
        if hasattr(self, 'charts_widget'):
            self.charts_widget.set_period(days)
    
    def calculate_forecast(self):
        """Рассчитать прогноз продаж"""
        try:
            days_map = {0: 7, 1: 14, 2: 30, 3: 60, 4: 90}
            forecast_days = days_map.get(self.forecast_days_combo.currentIndex(), 30)
            
            method_map = {0: "linear", 1: "average", 2: "trend"}
            method = method_map.get(self.forecast_method_combo.currentIndex(), "linear")
            
            forecast_data = self.statistics_manager.forecast_sales(days=forecast_days, method=method)
            
            if not forecast_data.get('forecast'):
                QMessageBox.warning(self, "Предупреждение",
                                  "Недостаточно данных для прогнозирования. Требуется минимум 7 дней с продажами.")
                return
            

            forecast = forecast_data['forecast']
            self.forecast_table.setRowCount(len(forecast))
            
            for row, item in enumerate(forecast):
                date_str = item['date']
                try:
                    dt = datetime.strptime(date_str, '%Y-%m-%d')
                    date_display = dt.strftime('%d.%m.%Y')
                except:
                    date_display = date_str
                
                self.forecast_table.setItem(row, 0, QTableWidgetItem(date_display))
                self.forecast_table.setItem(row, 1, QTableWidgetItem(f"{item['predicted_revenue']:.2f} руб."))
            
            self.forecast_table.resizeColumnsToContents()
            

            confidence_ru = {'high': 'Высокая', 'medium': 'Средняя', 'low': 'Низкая'}
            trend_ru = {'increasing': 'Растущий', 'decreasing': 'Падающий', 'stable': 'Стабильный'}
            method_ru = {'linear': 'Линейная регрессия', 'average': 'Среднее значение', 'trend': 'Тренд'}
            
            summary_text = f"""
            <b>Прогноз продаж:</b><br>
            Период: {forecast_days} дней<br>
            Метод: {method_ru.get(forecast_data.get('method', ''), forecast_data.get('method', ''))}<br>
            Общая прогнозируемая выручка: {forecast_data.get('total_forecasted_revenue', 0):.2f} руб.<br>
            Средняя дневная выручка: {forecast_data.get('average_daily_revenue', 0):.2f} руб.<br>
            Тренд: {trend_ru.get(forecast_data.get('trend', ''), forecast_data.get('trend', ''))}<br>
            Уверенность прогноза: {confidence_ru.get(forecast_data.get('confidence', ''), forecast_data.get('confidence', ''))}
            """
            self.forecast_summary_label.setText(summary_text)
            
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при расчете прогноза: {str(e)}")

