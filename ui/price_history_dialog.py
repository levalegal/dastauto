from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QMessageBox,
                             QComboBox, QGroupBox, QWidget)
from PyQt5.QtCore import Qt
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


class PriceHistoryDialog(QDialog):
    def __init__(self, db, product_id: int, product_name: str, parent=None):
        super().__init__(parent)
        self.db = db
        self.product_id = product_id
        self.product_name = product_name
        self.init_ui()
        self.load_history()
    
    def init_ui(self):
        self.setWindowTitle(f"📈 История цен - {self.product_name}")
        self.setModal(True)
        self.setMinimumWidth(1100)
        self.setMinimumHeight(750)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title = QLabel(f"📈 История изменения цен: {self.product_name}")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #0f172a;
            padding: 15px 0;
            letter-spacing: -0.5px;
        """)
        layout.addWidget(title)
        
        controls_layout = QHBoxLayout()
        period_label = QLabel("📅 Период:")
        period_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #475569;")
        controls_layout.addWidget(period_label)
        
        self.period_combo = QComboBox()
        self.period_combo.addItems(["7 дней", "30 дней", "90 дней", "180 дней", "1 год", "Все время"])
        self.period_combo.setCurrentText("30 дней")
        self.period_combo.currentIndexChanged.connect(self.update_chart)
        self.period_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
                min-width: 150px;
            }
        """)
        controls_layout.addWidget(self.period_combo)
        
        controls_layout.addStretch()
        layout.addLayout(controls_layout)
        
        chart_group = QGroupBox("📊 График изменения цен")
        chart_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        chart_layout = QVBoxLayout()
        
        self.figure = Figure(figsize=(10, 4))
        self.canvas = FigureCanvas(self.figure)
        chart_layout.addWidget(self.canvas)
        
        chart_group.setLayout(chart_layout)
        layout.addWidget(chart_group)
        
        table_label = QLabel("📋 Таблица изменений:")
        table_label.setStyleSheet("font-weight: 600; font-size: 14px; color: #475569; padding: 5px 0;")
        layout.addWidget(table_label)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels([
            "📅 Дата изменения", "💰 Старая цена", "💰 Новая цена", "📊 Изменение"
        ])
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.history_table.horizontalHeader().setStretchLastSection(True)
        self.history_table.setShowGrid(False)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setStyleSheet("""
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
        layout.addWidget(self.history_table)
        
        stats_layout = QHBoxLayout()
        self.stats_label = QLabel("")
        self.stats_label.setStyleSheet("""
            font-weight: 600;
            font-size: 13px;
            padding: 12px 16px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #f8fafc, stop:1 #f1f5f9);
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            color: #0f172a;
        """)
        stats_layout.addWidget(self.stats_label)
        stats_layout.addStretch()
        layout.addLayout(stats_layout)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        close_btn = QPushButton("✔️ Закрыть")
        close_btn.clicked.connect(self.accept)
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
    
    def get_days_from_period(self, period: str) -> int:
        period_map = {
            "7 дней": 7,
            "30 дней": 30,
            "90 дней": 90,
            "180 дней": 180,
            "1 год": 365,
            "Все время": 9999
        }
        return period_map.get(period, 30)
    
    def load_history(self):
        history = self.db.get_price_history(self.product_id)
        self.history_table.setRowCount(len(history))
        
        for row, record in enumerate(history):
            date_str = record.get('changed_at', '')
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime('%d.%m.%Y %H:%M:%S')
                except:
                    pass
            
            old_price = record.get('old_price')
            new_price = record.get('new_price', 0)
            
            self.history_table.setItem(row, 0, QTableWidgetItem(date_str))
            if old_price is not None:
                self.history_table.setItem(row, 1, QTableWidgetItem(f"{old_price:.2f} руб."))
            else:
                self.history_table.setItem(row, 1, QTableWidgetItem("—"))
            self.history_table.setItem(row, 2, QTableWidgetItem(f"{new_price:.2f} руб."))
            
            if old_price is not None and old_price > 0:
                change = new_price - old_price
                change_percent = (change / old_price) * 100
                change_text = f"{change:+.2f} руб. ({change_percent:+.2f}%)"
                change_item = QTableWidgetItem(change_text)
                if change > 0:
                    change_item.setForeground(Qt.red)
                elif change < 0:
                    change_item.setForeground(Qt.green)
                self.history_table.setItem(row, 3, change_item)
            else:
                self.history_table.setItem(row, 3, QTableWidgetItem("—"))
        
        self.history_table.resizeColumnsToContents()
        self.update_chart()
        self.update_stats()
    
    def update_chart(self):
        period = self.period_combo.currentText()
        days = self.get_days_from_period(period)
        
        chart_data = self.db.get_price_chart_data(self.product_id, days)
        
        if not chart_data:
            self.figure.clear()
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, '📊 Нет данных за выбранный период', 
                   ha='center', va='center', transform=ax.transAxes,
                   fontsize=14, color='#64748b', fontweight='bold')
            ax.axis('off')
            self.figure.patch.set_facecolor('#ffffff')
            self.canvas.draw()
            return
        
        dates = []
        prices = []
        
        for record in chart_data:
            date_str = record.get('changed_at', '')
            try:
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                dates.append(dt)
                prices.append(record.get('new_price', 0))
            except:
                continue
        
        if not dates:
            return
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(dates, prices, marker='o', linestyle='-', linewidth=3, markersize=6, 
                color='#6366f1', markerfacecolor='#818cf8', markeredgecolor='#4f46e5', markeredgewidth=2)
        ax.fill_between(dates, prices, alpha=0.2, color='#818cf8')
        ax.set_xlabel('Дата', fontsize=11, fontweight='bold', color='#475569')
        ax.set_ylabel('Цена (₽)', fontsize=11, fontweight='bold', color='#475569')
        ax.set_title(f'📈 Изменение цены за {period.lower()}', fontsize=14, fontweight='bold', color='#0f172a', pad=15)
        ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#e2e8f0')
        ax.spines['bottom'].set_color('#e2e8f0')
        ax.tick_params(axis='x', rotation=45, colors='#64748b')
        ax.tick_params(axis='y', colors='#64748b')
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f} ₽'.replace(',', ' ')))
        self.figure.patch.set_facecolor('#ffffff')
        self.figure.tight_layout()
        self.canvas.draw()
    
    def update_stats(self):
        period = self.period_combo.currentText()
        days = self.get_days_from_period(period)
        
        history = self.db.get_price_history(self.product_id)
        if not history:
            self.stats_label.setText("Нет данных")
            return
        
        chart_data = self.db.get_price_chart_data(self.product_id, days)
        if not chart_data:
            self.stats_label.setText(f"Нет данных за {period.lower()}")
            return
        
        prices = [record.get('new_price', 0) for record in chart_data]
        if not prices:
            return
        
        current_price = prices[-1] if prices else 0
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        
        first_price = prices[0] if prices else current_price
        price_change = current_price - first_price
        price_change_percent = (price_change / first_price * 100) if first_price > 0 else 0
        
        stats_text = (
            f"Текущая цена: {current_price:.2f} руб. | "
            f"Минимальная: {min_price:.2f} руб. | "
            f"Максимальная: {max_price:.2f} руб. | "
            f"Средняя: {avg_price:.2f} руб. | "
            f"Изменение за период: {price_change:+.2f} руб. ({price_change_percent:+.2f}%)"
        )
        self.stats_label.setText(stats_text)

