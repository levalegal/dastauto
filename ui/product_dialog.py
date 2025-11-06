from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTextEdit, QPushButton, QSpinBox,
                             QDoubleSpinBox, QMessageBox, QFormLayout, QComboBox)
from PyQt5.QtCore import Qt
from core.barcode_manager import BarcodeManager


class ProductDialog(QDialog):
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self.product = product
        self.db = parent.db if parent else None
        self.barcode_manager = BarcodeManager()
        self.init_ui()
        
        if product:
            self.load_product_data()
    
    def init_ui(self):
        self.setWindowTitle("➕ Добавить товар" if not self.product else "✏️ Редактировать товар")
        self.setModal(True)
        self.setMinimumWidth(600)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title_label = QLabel("➕ Добавить товар" if not self.product else "✏️ Редактировать товар")
        title_label.setStyleSheet("""
            font-size: 20px;
            font-weight: 700;
            color: #0f172a;
            padding: 10px 0;
        """)
        layout.addWidget(title_label)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название товара")
        self.name_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("📦 Название:*", self.name_input)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Введите описание товара")
        self.description_input.setMaximumHeight(100)
        self.description_input.setStyleSheet("""
            QTextEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("📝 Описание:", self.description_input)
        
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimum(0.0)
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix("")
        self.price_input.setSuffix(" ₽")
        self.price_input.setStyleSheet("""
            QDoubleSpinBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("💰 Цена:*", self.price_input)
        
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(0)
        self.quantity_input.setMaximum(999999)
        self.quantity_input.setStyleSheet("""
            QSpinBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("📊 Количество:", self.quantity_input)
        
        self.min_quantity_input = QSpinBox()
        self.min_quantity_input.setMinimum(0)
        self.min_quantity_input.setMaximum(999999)
        self.min_quantity_input.setValue(0)
        self.min_quantity_input.setToolTip("Минимальное количество для уведомления о низких остатках")
        self.min_quantity_input.setStyleSheet("""
            QSpinBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("⚠️ Мин. количество:", self.min_quantity_input)
        
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.setInsertPolicy(QComboBox.NoInsert)
        self.category_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        if self.db:
            self.load_categories()
        form_layout.addRow("🏷️ Категория:", self.category_combo)
        
        self.supplier_combo = QComboBox()
        self.supplier_combo.addItem("Без поставщика", None)
        self.supplier_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        if self.db:
            self.load_suppliers()
        form_layout.addRow("🚚 Поставщик:", self.supplier_combo)
        
        # Поле для штрих-кода
        barcode_layout = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Введите или отсканируйте штрих-код")
        self.barcode_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        barcode_layout.addWidget(self.barcode_input)
        
        self.generate_barcode_btn = QPushButton("🔲 Сгенерировать")
        self.generate_barcode_btn.setToolTip("Автоматически сгенерировать штрих-код")
        self.generate_barcode_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #475569;
                padding: 10px 15px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
            }
        """)
        self.generate_barcode_btn.clicked.connect(self.generate_barcode)
        barcode_layout.addWidget(self.generate_barcode_btn)
        
        form_layout.addRow("📊 Штрих-код:", barcode_layout)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        self.cancel_btn = QPushButton("❌ Отмена")
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #e2e8f0;
                color: #475569;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #cbd5e1;
            }
        """)
        buttons_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("✅ Сохранить")
        self.save_btn.clicked.connect(self.save_product)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #818cf8, stop:1 #6366f1);
            }
            QPushButton:pressed {
                background: #4f46e5;
            }
        """)
        buttons_layout.addWidget(self.save_btn)
        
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
    
    def load_suppliers(self):
        if not self.db:
            return
        suppliers = self.db.get_suppliers()
        current_supplier_id = self.supplier_combo.currentData()
        self.supplier_combo.clear()
        self.supplier_combo.addItem("Без поставщика", None)
        
        for supplier in suppliers:
            self.supplier_combo.addItem(supplier['name'], supplier['id'])
        
        if current_supplier_id:
            index = self.supplier_combo.findData(current_supplier_id)
            if index >= 0:
                self.supplier_combo.setCurrentIndex(index)
    
    def load_product_data(self):
        if not self.product:
            return
        
        self.name_input.setText(self.product['name'])
        self.description_input.setPlainText(self.product['description'] or '')
        self.price_input.setValue(self.product['price'])
        self.quantity_input.setValue(self.product['quantity'])
        self.min_quantity_input.setValue(self.product.get('min_quantity', 0))
        
        self.load_categories()
        self.load_suppliers()
        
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
        
        supplier_id = self.product.get('supplier_id')
        if supplier_id:
            index = self.supplier_combo.findData(supplier_id)
            if index >= 0:
                self.supplier_combo.setCurrentIndex(index)
        
        # Загрузка штрих-кода
        barcode = self.product.get('barcode', '')
        if barcode:
            self.barcode_input.setText(barcode)
    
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
        
        # Валидация штрих-кода
        barcode = self.barcode_input.text().strip()
        if barcode:
            if len(barcode) > 50:
                QMessageBox.warning(self, "Ошибка валидации", "Штрих-код не должен превышать 50 символов")
                self.barcode_input.setFocus()
                return False
            
            # Проверка уникальности штрих-кода
            if self.db:
                product_id = self.product['id'] if self.product else None
                if self.db.check_barcode_exists(barcode, exclude_product_id=product_id):
                    QMessageBox.warning(
                        self, 
                        "Ошибка валидации", 
                        f"Товар с штрих-кодом '{barcode}' уже существует"
                    )
                    self.barcode_input.setFocus()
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
        supplier_id = self.supplier_combo.currentData()
        barcode = self.barcode_input.text().strip() or None
        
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
                    category_id,
                    barcode
                )
                QMessageBox.information(self, "Успех", "Товар успешно обновлен")
            else:
                product_id = self.db.add_product(
                    name, description, price, quantity, category, 
                    min_quantity, category_id, barcode
                )
                # Если штрих-код не указан, генерируем автоматически
                if not barcode:
                    generated_barcode = self.barcode_manager.generate_unique_barcode(product_id)
                    self.db.update_product(
                        product_id, name, description, price, quantity,
                        category, min_quantity, category_id, generated_barcode
                    )
                QMessageBox.information(self, "Успех", "Товар успешно добавлен")
            
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении: {str(e)}")
    
    def generate_barcode(self):
        """Генерация уникального штрих-кода"""
        if self.product:
            # Для существующего товара генерируем на основе ID
            product_id = self.product['id']
        else:
            # Для нового товара используем временный ID
            product_id = 999999  # Временный ID, будет заменен при сохранении
        
        generated_barcode = self.barcode_manager.generate_unique_barcode(product_id)
        self.barcode_input.setText(generated_barcode)
