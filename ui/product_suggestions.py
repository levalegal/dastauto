from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QComboBox,
                             QMessageBox, QGroupBox, QFormLayout, QSplitter)
from PyQt5.QtCore import Qt


class ProductSuggestionsWindow(QDialog):
    def __init__(self, db, parent=None, selected_product_id=None):
        super().__init__(parent)
        self.db = db
        self.selected_product_id = selected_product_id
        self.init_ui()
        if selected_product_id:
            self.load_suggestions_for_product(selected_product_id)
        else:
            self.load_all_suggestions()
    
    def init_ui(self):
        self.setWindowTitle("Управление предложениями товаров")
        self.setModal(False)
        self.setGeometry(100, 100, 1000, 700)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        title = QLabel("Предложения дополнительных товаров")
        title.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        add_group = QGroupBox("Добавить предложение")
        add_layout = QFormLayout()
        
        self.main_product_combo = QComboBox()
        self.load_products()
        if self.selected_product_id:
            index = self.main_product_combo.findData(self.selected_product_id)
            if index >= 0:
                self.main_product_combo.setCurrentIndex(index)
        add_layout.addRow("Основной товар:*", self.main_product_combo)
        
        self.suggested_product_combo = QComboBox()
        self.load_products()
        add_layout.addRow("Предлагаемый товар:*", self.suggested_product_combo)
        
        add_suggestion_btn = QPushButton("Добавить предложение")
        add_suggestion_btn.clicked.connect(self.add_suggestion)
        add_layout.addRow("", add_suggestion_btn)
        
        add_group.setLayout(add_layout)
        layout.addWidget(add_group)
        
        view_buttons = QHBoxLayout()
        self.view_all_btn = QPushButton("Все предложения")
        self.view_all_btn.clicked.connect(self.load_all_suggestions)
        self.view_all_btn.setStyleSheet("padding: 8px;")
        view_buttons.addWidget(self.view_all_btn)
        
        self.view_selected_btn = QPushButton("Для выбранного товара")
        self.view_selected_btn.clicked.connect(self.view_selected_product)
        self.view_selected_btn.setStyleSheet("padding: 8px;")
        view_buttons.addWidget(self.view_selected_btn)
        
        view_buttons.addStretch()
        layout.addLayout(view_buttons)
        
        self.suggestions_table = QTableWidget()
        self.suggestions_table.setColumnCount(3)
        self.suggestions_table.setHorizontalHeaderLabels([
            "Основной товар", "Предлагаемый товар", "Действия"
        ])
        self.suggestions_table.horizontalHeader().setStretchLastSection(True)
        self.suggestions_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.suggestions_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.suggestions_table)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.refresh_view)
        buttons_layout.addWidget(refresh_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_products(self):
        products = self.db.get_all_products()
        
        current_main = self.main_product_combo.currentData()
        self.main_product_combo.clear()
        self.main_product_combo.addItem("-- Выберите товар --", None)
        for product in products:
            self.main_product_combo.addItem(product['name'], product['id'])
        if current_main:
            index = self.main_product_combo.findData(current_main)
            if index >= 0:
                self.main_product_combo.setCurrentIndex(index)
        
        current_suggested = self.suggested_product_combo.currentData()
        self.suggested_product_combo.clear()
        self.suggested_product_combo.addItem("-- Выберите товар --", None)
        for product in products:
            self.suggested_product_combo.addItem(product['name'], product['id'])
        if current_suggested:
            index = self.suggested_product_combo.findData(current_suggested)
            if index >= 0:
                self.suggested_product_combo.setCurrentIndex(index)
    
    def load_all_suggestions(self):
        suggestions = self.db.get_all_suggestions()
        self.suggestions_table.setRowCount(len(suggestions))
        
        for row, suggestion in enumerate(suggestions):
            self.suggestions_table.setItem(
                row, 0,
                QTableWidgetItem(suggestion.get('main_product_name', ''))
            )
            self.suggestions_table.setItem(
                row, 1,
                QTableWidgetItem(suggestion.get('suggested_product_name', ''))
            )
            
            delete_btn = QPushButton("Удалить")
            delete_btn.clicked.connect(
                lambda checked, mid=suggestion['main_product_id'],
                sid=suggestion['suggested_product_id']:
                self.delete_suggestion(mid, sid)
            )
            self.suggestions_table.setCellWidget(row, 2, delete_btn)
        
        self.suggestions_table.resizeColumnsToContents()
        self.current_view_mode = "all"
    
    def load_suggestions_for_product(self, product_id):
        suggestions = self.db.get_suggestions(product_id)
        self.suggestions_table.setRowCount(len(suggestions))
        
        product = self.db.get_product(product_id)
        main_product_name = product['name'] if product else "Неизвестный товар"
        
        for row, suggestion in enumerate(suggestions):
            self.suggestions_table.setItem(
                row, 0,
                QTableWidgetItem(main_product_name)
            )
            self.suggestions_table.setItem(
                row, 1,
                QTableWidgetItem(suggestion.get('name', ''))
            )
            
            delete_btn = QPushButton("Удалить")
            delete_btn.clicked.connect(
                lambda checked, mid=product_id, sid=suggestion['id']:
                self.delete_suggestion(mid, sid)
            )
            self.suggestions_table.setCellWidget(row, 2, delete_btn)
        
        self.suggestions_table.resizeColumnsToContents()
        self.current_view_mode = "selected"
        self.current_product_id = product_id
    
    def view_selected_product(self):
        product_id = self.main_product_combo.currentData()
        if not product_id:
            QMessageBox.warning(self, "Ошибка", "Выберите основной товар")
            return
        
        self.load_suggestions_for_product(product_id)
    
    def refresh_view(self):
        if hasattr(self, 'current_view_mode'):
            if self.current_view_mode == "all":
                self.load_all_suggestions()
            else:
                self.load_suggestions_for_product(self.current_product_id)
        else:
            self.load_all_suggestions()
    
    def add_suggestion(self):
        main_product_id = self.main_product_combo.currentData()
        suggested_product_id = self.suggested_product_combo.currentData()
        
        if not main_product_id or not suggested_product_id:
            QMessageBox.warning(self, "Ошибка", "Выберите оба товара")
            return
        
        if main_product_id == suggested_product_id:
            QMessageBox.warning(self, "Ошибка", "Основной и предлагаемый товар не могут быть одинаковыми")
            return
        
        existing_suggestions = self.db.get_suggestions(main_product_id)
        if any(s['id'] == suggested_product_id for s in existing_suggestions):
            QMessageBox.warning(self, "Ошибка", "Это предложение уже существует")
            return
        
        try:
            success = self.db.add_suggestion(main_product_id, suggested_product_id)
            if success:
                QMessageBox.information(self, "Успех", "Предложение добавлено")
                self.refresh_view()
            else:
                QMessageBox.warning(self, "Ошибка", "Предложение уже существует")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении: {str(e)}")
    
    def delete_suggestion(self, main_product_id, suggested_product_id):
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите удалить это предложение?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_suggestion(main_product_id, suggested_product_id)
                QMessageBox.information(self, "Успех", "Предложение удалено")
                self.refresh_view()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении: {str(e)}")
