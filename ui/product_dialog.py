from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTextEdit, QPushButton, QSpinBox,
                             QDoubleSpinBox, QMessageBox, QFormLayout, QComboBox)
from PyQt5.QtCore import Qt


class ProductDialog(QDialog):
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self.product = product
        self.db = parent.db if parent else None
        self.init_ui()
        
        if product:
            self.load_product_data()
    
    def init_ui(self):
        self.setWindowTitle("Добавить товар" if not self.product else "Редактировать товар")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        form_layout = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название товара")
        form_layout.addRow("Название:*", self.name_input)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Введите описание товара")
        self.description_input.setMaximumHeight(100)
        form_layout.addRow("Описание:", self.description_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimum(0.0)
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix("")
        self.price_input.setSuffix(" руб.")
        form_layout.addRow("Цена:*", self.price_input)
        
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(0)
        self.quantity_input.setMaximum(999999)
        form_layout.addRow("Количество:", self.quantity_input)
        
        self.min_quantity_input = QSpinBox()
        self.min_quantity_input.setMinimum(0)
        self.min_quantity_input.setMaximum(999999)
        self.min_quantity_input.setValue(0)
        self.min_quantity_input.setToolTip("Минимальное количество для уведомления о низких остатках")
        form_layout.addRow("Мин. количество:", self.min_quantity_input)
        
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.setInsertPolicy(QComboBox.NoInsert)
        if self.db:
            self.load_categories()
        form_layout.addRow("Категория:", self.category_combo)
        
        layout.addLayout(form_layout)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.save_product)
        self.save_btn.setStyleSheet("padding: 8px; font-size: 12px;")
        buttons_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setStyleSheet("padding: 8px; font-size: 12px;")
        buttons_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_categories(self):
        if not self.db:
            return
        categories = self.db.get_categories_tree()
        current_text = self.category_combo.currentText()
        self.category_combo.clear()
        
        for cat in categories:
            if cat.get('parent_id') is None:
                display_name = cat['name']
                self.category_combo.addItem(display_name, cat['id'])
            else:
                path = self.db.get_category_path(cat['id'])
                display_name = " > ".join([c['name'] for c in path])
                self.category_combo.addItem(display_name, cat['id'])
        
        if current_text:
            index = self.category_combo.findText(current_text)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
            else:
                self.category_combo.setEditText(current_text)
    
    def load_product_data(self):
        if not self.product:
            return
        
        self.name_input.setText(self.product['name'])
        self.description_input.setPlainText(self.product['description'] or '')
        self.price_input.setValue(self.product['price'])
        self.quantity_input.setValue(self.product['quantity'])
        self.min_quantity_input.setValue(self.product.get('min_quantity', 0))
        
        self.load_categories()
        
        category_id = self.product.get('category_id')
        if category_id:
            index = self.category_combo.findData(category_id)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
        else:
            category = self.product.get('category', '')
            if category:
                index = self.category_combo.findText(category)
                if index >= 0:
                    self.category_combo.setCurrentIndex(index)
                else:
                    self.category_combo.setEditText(category)
    
    def validate_input(self) -> bool:
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка валидации", "Название товара обязательно для заполнения")
            self.name_input.setFocus()
            return False
        
        if len(name) > 200:
            QMessageBox.warning(self, "Ошибка валидации", "Название товара не должно превышать 200 символов")
            self.name_input.setFocus()
            return False
        
        price = self.price_input.value()
        if price <= 0:
            QMessageBox.warning(self, "Ошибка валидации", "Цена должна быть больше нуля")
            self.price_input.setFocus()
            return False
        
        if price > 999999.99:
            QMessageBox.warning(self, "Ошибка валидации", "Цена не должна превышать 999999.99 руб.")
            self.price_input.setFocus()
            return False
        
        quantity = self.quantity_input.value()
        if quantity < 0:
            QMessageBox.warning(self, "Ошибка валидации", "Количество не может быть отрицательным")
            self.quantity_input.setFocus()
            return False
        
        if quantity > 999999:
            QMessageBox.warning(self, "Ошибка валидации", "Количество не должно превышать 999999")
            self.quantity_input.setFocus()
            return False
        
        description = self.description_input.toPlainText().strip()
        if len(description) > 1000:
            QMessageBox.warning(self, "Ошибка валидации", "Описание не должно превышать 1000 символов")
            self.description_input.setFocus()
            return False
        
        category = self.category_combo.currentText().strip()
        if category and len(category) > 100:
            QMessageBox.warning(self, "Ошибка валидации", "Категория не должна превышать 100 символов")
            self.category_combo.setFocus()
            return False
        
        return True
    
    def save_product(self):
        if not self.validate_input():
            return
        
        if not self.db:
            QMessageBox.warning(self, "Ошибка", "База данных не инициализирована")
            return
        
        name = self.name_input.text().strip()
        description = self.description_input.toPlainText().strip()
        price = self.price_input.value()
        quantity = self.quantity_input.value()
        min_quantity = self.min_quantity_input.value()
        category = self.category_combo.currentText().strip()
        category_id = self.category_combo.currentData()
        
        if not category_id and category:
            category_obj = self.db.get_category_by_name(category)
            if category_obj:
                category_id = category_obj['id']
        
        if min_quantity > quantity:
            reply = QMessageBox.question(
                self,
                "Предупреждение",
                "Минимальное количество больше текущего количества. Продолжить?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        
        try:
            if self.product:
                self.db.update_product(
                    self.product['id'],
                    name,
                    description,
                    price,
                    quantity,
                    category,
                    min_quantity,
                    category_id
                )
                QMessageBox.information(self, "Успех", "Товар успешно обновлен")
            else:
                self.db.add_product(name, description, price, quantity, category, min_quantity, category_id)
                QMessageBox.information(self, "Успех", "Товар успешно добавлен")
            
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении: {str(e)}")
