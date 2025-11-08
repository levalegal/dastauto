from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QSpinBox, QDoubleSpinBox, QMessageBox, QComboBox,
                             QGroupBox, QFormLayout)
from PyQt5.QtCore import Qt
from datetime import datetime


class PurchaseHistoryWindow(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        self.load_history()
    
    def init_ui(self):
        self.setWindowTitle("История покупок")
        self.setModal(False)
        self.setGeometry(100, 100, 1000, 600)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        title = QLabel("История покупок")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        add_group = QGroupBox("Добавить покупку")
        add_layout = QFormLayout()
        
        self.product_combo = QComboBox()
        self.product_combo.currentIndexChanged.connect(self.update_price)
        self.load_products()
        add_layout.addRow("Товар:*", self.product_combo)
        
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(1)
        self.quantity_input.setMaximum(9999)
        self.quantity_input.setValue(1)
        add_layout.addRow("Количество:*", self.quantity_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimum(0.01)
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setSuffix(" руб.")
        add_layout.addRow("Цена:*", self.price_input)
        
        self.customer_input = QLineEdit()
        self.customer_input.setPlaceholderText("Имя клиента (необязательно)")
        add_layout.addRow("Клиент:", self.customer_input)
        
        add_purchase_btn = QPushButton("Добавить покупку")
        add_purchase_btn.clicked.connect(self.add_purchase)
        add_layout.addRow("", add_purchase_btn)
        
        add_group.setLayout(add_layout)
        layout.addWidget(add_group)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            "ID", "Товар", "Категория", "Количество", "Цена", "Клиент", "Дата"
        ])
        self.history_table.horizontalHeader().setStretchLastSection(True)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.history_table)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_history)
        buttons_layout.addWidget(refresh_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_products(self):
        products = self.db.get_all_products()
        current_selection = self.product_combo.currentData()
        self.product_combo.clear()
        self.product_combo.addItem("-- Выберите товар --", None)
        for product in products:
            self.product_combo.addItem(
                f"{product['name']} ({product['price']:.2f} руб.)",
                product['id']
            )
        if current_selection:
            index = self.product_combo.findData(current_selection)
            if index >= 0:
                self.product_combo.setCurrentIndex(index)
    
    def update_price(self):
        product_id = self.product_combo.currentData()
        if product_id:
            product = self.db.get_product(product_id)
            if product:
                self.price_input.setValue(product['price'])
    
    def load_history(self):
        purchases = self.db.get_purchase_history()
        self.history_table.setRowCount(len(purchases))
        
        for row, purchase in enumerate(purchases):
            self.history_table.setItem(row, 0, QTableWidgetItem(str(purchase['id'])))
            self.history_table.setItem(row, 1, QTableWidgetItem(purchase.get('product_name', '')))
            self.history_table.setItem(row, 2, QTableWidgetItem(purchase.get('category', '')))
            self.history_table.setItem(row, 3, QTableWidgetItem(str(purchase['quantity'])))
            self.history_table.setItem(row, 4, QTableWidgetItem(f"{purchase['price']:.2f} руб."))
            self.history_table.setItem(row, 5, QTableWidgetItem(purchase.get('customer_name', '')))
            
            date_str = purchase.get('purchase_date', '')
            if date_str:
                try:
                    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = dt.strftime('%d.%m.%Y %H:%M')
                except:
                    pass
            self.history_table.setItem(row, 6, QTableWidgetItem(date_str))
        
        self.history_table.resizeColumnsToContents()
    
    def add_purchase(self):
        product_id = self.product_combo.currentData()
        if not product_id:
            QMessageBox.warning(self, "Ошибка", "Выберите товар")
            return
        
        quantity = self.quantity_input.value()
        price = self.price_input.value()
        customer_name = self.customer_input.text().strip()
        
        product = self.db.get_product(product_id)
        if product['quantity'] < quantity:
            reply = QMessageBox.question(
                self,
                "Предупреждение",
                f"На складе недостаточно товара. Доступно: {product['quantity']}. "
                f"Продолжить покупку?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        
        try:
            self.db.add_purchase(product_id, quantity, price, customer_name)
            QMessageBox.information(self, "Успех", "Покупка добавлена")
            self.load_history()
            self.load_products()
            self.quantity_input.setValue(1)
            self.customer_input.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении покупки: {str(e)}")
