from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QMessageBox)
from PyQt5.QtCore import Qt
from datetime import datetime


class ProductHistoryDialog(QDialog):
    def __init__(self, db, product_id: int, product_name: str, parent=None):
        super().__init__(parent)
        self.db = db
        self.product_id = product_id
        self.product_name = product_name
        self.init_ui()
        self.load_history()
    
    def init_ui(self):
        self.setWindowTitle(f"История изменений: {self.product_name}")
        self.setModal(True)
        self.setMinimumWidth(700)
        self.setMinimumHeight(500)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        title = QLabel(f"История изменений товара: {self.product_name}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels([
            "Дата", "Поле", "Старое значение", "Новое значение", "Время"
        ])
        self.history_table.horizontalHeader().setStretchLastSection(True)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.history_table)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_history(self):
        history = self.db.get_product_history(self.product_id)
        self.history_table.setRowCount(len(history))
        
        field_names = {
            'name': 'Название',
            'description': 'Описание',
            'price': 'Цена',
            'quantity': 'Количество',
            'category': 'Категория',
            'min_quantity': 'Мин. количество'
        }
        
        for row, record in enumerate(history):
            date_str = record.get('changed_at', '')
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime('%d.%m.%Y %H:%M:%S')
                except:
                    pass
            
            field_name = field_names.get(record.get('field_name', ''), record.get('field_name', ''))
            
            self.history_table.setItem(row, 0, QTableWidgetItem(date_str))
            self.history_table.setItem(row, 1, QTableWidgetItem(field_name))
            self.history_table.setItem(row, 2, QTableWidgetItem(str(record.get('old_value', ''))))
            self.history_table.setItem(row, 3, QTableWidgetItem(str(record.get('new_value', ''))))
            self.history_table.setItem(row, 4, QTableWidgetItem(date_str.split(' ')[1] if ' ' in date_str else ''))
        
        self.history_table.resizeColumnsToContents()
        
        if len(history) == 0:
            QMessageBox.information(self, "Информация", "История изменений пуста")

