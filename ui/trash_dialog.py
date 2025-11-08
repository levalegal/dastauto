from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QMessageBox)
from PyQt5.QtCore import Qt
from datetime import datetime


class TrashDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        self.load_deleted_products()
    
    def init_ui(self):
        self.setWindowTitle("Корзина - Удаленные товары")
        self.setModal(True)
        self.setMinimumWidth(900)
        self.setMinimumHeight(500)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        title = QLabel("Корзина - Удаленные товары")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        self.trash_table = QTableWidget()
        self.trash_table.setColumnCount(7)
        self.trash_table.setHorizontalHeaderLabels([
            "ID", "Название", "Описание", "Цена", "Количество", "Категория", "Удалено"
        ])
        self.trash_table.horizontalHeader().setStretchLastSection(True)
        self.trash_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.trash_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.trash_table.setSelectionMode(QTableWidget.ExtendedSelection)
        layout.addWidget(self.trash_table)
        
        buttons_layout = QHBoxLayout()
        
        restore_btn = QPushButton("Восстановить выбранные")
        restore_btn.clicked.connect(self.restore_selected)
        restore_btn.setStyleSheet("padding: 8px; font-size: 12px; background-color: #90EE90;")
        buttons_layout.addWidget(restore_btn)
        
        delete_btn = QPushButton("Удалить навсегда")
        delete_btn.clicked.connect(self.permanently_delete)
        delete_btn.setStyleSheet("padding: 8px; font-size: 12px; background-color: #FF6B6B;")
        buttons_layout.addWidget(delete_btn)
        
        clear_btn = QPushButton("Очистить корзину")
        clear_btn.clicked.connect(self.clear_trash)
        clear_btn.setStyleSheet("padding: 8px; font-size: 12px; background-color: #FF4444;")
        buttons_layout.addWidget(clear_btn)
        
        buttons_layout.addStretch()
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.load_deleted_products)
        buttons_layout.addWidget(refresh_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def get_selected_ids(self) -> list:
        selected_ids = []
        for item in self.trash_table.selectedItems():
            row = item.row()
            id_item = self.trash_table.item(row, 0)
            if id_item:
                product_id = int(id_item.text())
                if product_id not in selected_ids:
                    selected_ids.append(product_id)
        return selected_ids
    
    def load_deleted_products(self):
        products = self.db.get_deleted_products()
        self.trash_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.trash_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.trash_table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.trash_table.setItem(row, 2, QTableWidgetItem(product.get('description', '')))
            self.trash_table.setItem(row, 3, QTableWidgetItem(f"{product['price']:.2f} руб."))
            self.trash_table.setItem(row, 4, QTableWidgetItem(str(product['quantity'])))
            self.trash_table.setItem(row, 5, QTableWidgetItem(product.get('category', '')))
            
            deleted_at = product.get('deleted_at', '')
            if deleted_at:
                try:
                    dt = datetime.fromisoformat(deleted_at.replace('Z', '+00:00'))
                    deleted_at = dt.strftime('%d.%m.%Y %H:%M')
                except:
                    pass
            self.trash_table.setItem(row, 6, QTableWidgetItem(deleted_at))
        
        self.trash_table.resizeColumnsToContents()
    
    def restore_selected(self):
        selected_ids = self.get_selected_ids()
        if not selected_ids:
            QMessageBox.warning(self, "Предупреждение", "Выберите товары для восстановления")
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Восстановить {len(selected_ids)} товар(ов)?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            restored = 0
            for product_id in selected_ids:
                try:
                    self.db.restore_product(product_id)
                    restored += 1
                except Exception as e:
                    QMessageBox.warning(self, "Ошибка", f"Ошибка при восстановлении товара ID {product_id}: {str(e)}")
            
            if restored > 0:
                QMessageBox.information(self, "Успех", f"Восстановлено {restored} товаров")
                self.load_deleted_products()
                self.accept()
    
    def permanently_delete(self):
        selected_ids = self.get_selected_ids()
        if not selected_ids:
            QMessageBox.warning(self, "Предупреждение", "Выберите товары для удаления")
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Удалить навсегда {len(selected_ids)} товар(ов)? Это действие нельзя отменить!",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            deleted = 0
            for product_id in selected_ids:
                try:
                    self.db.permanently_delete_product(product_id)
                    deleted += 1
                except Exception as e:
                    QMessageBox.warning(self, "Ошибка", f"Ошибка при удалении товара ID {product_id}: {str(e)}")
            
            if deleted > 0:
                QMessageBox.information(self, "Успех", f"Удалено {deleted} товаров")
                self.load_deleted_products()
    
    def clear_trash(self):
        products = self.db.get_deleted_products()
        if not products:
            QMessageBox.information(self, "Информация", "Корзина пуста")
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Очистить корзину? Будет удалено {len(products)} товаров навсегда. Это действие нельзя отменить!",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            deleted = 0
            for product in products:
                try:
                    self.db.permanently_delete_product(product['id'])
                    deleted += 1
                except Exception as e:
                    pass
            
            QMessageBox.information(self, "Успех", f"Корзина очищена. Удалено {deleted} товаров")
            self.load_deleted_products()

