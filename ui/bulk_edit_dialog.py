from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QMessageBox, QGroupBox, QDoubleSpinBox,
                             QSpinBox, QLineEdit, QComboBox, QCheckBox)
from PyQt5.QtCore import Qt


class BulkEditDialog(QDialog):
    def __init__(self, db, selected_ids: list, parent=None):
        super().__init__(parent)
        self.db = db
        self.selected_ids = selected_ids
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"Массовое редактирование ({len(self.selected_ids)} товаров)")
        self.setModal(True)
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        info_label = QLabel(f"Выбрано товаров: {len(self.selected_ids)}")
        info_label.setStyleSheet("font-weight: bold; padding: 5px;")
        layout.addWidget(info_label)
        
        note_label = QLabel("Оставьте поля пустыми, если не хотите изменять это значение")
        note_label.setStyleSheet("color: gray; font-size: 10px; padding: 5px;")
        layout.addWidget(note_label)
        
        edit_group = QGroupBox("Изменения")
        edit_layout = QVBoxLayout()
        
        self.change_price_check = QCheckBox("Изменить цену")
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimum(0.0)
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setSuffix(" руб.")
        self.price_input.setEnabled(False)
        self.change_price_check.toggled.connect(self.price_input.setEnabled)
        price_layout = QHBoxLayout()
        price_layout.addWidget(self.change_price_check)
        price_layout.addWidget(self.price_input)
        price_layout.addStretch()
        edit_layout.addLayout(price_layout)
        
        self.change_quantity_check = QCheckBox("Изменить количество")
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(-999999)
        self.quantity_input.setMaximum(999999)
        self.quantity_input.setValue(0)
        self.quantity_input.setPrefix("±")
        self.quantity_input.setToolTip("Положительное значение увеличит, отрицательное уменьшит количество")
        self.quantity_input.setEnabled(False)
        self.change_quantity_check.toggled.connect(self.quantity_input.setEnabled)
        quantity_layout = QHBoxLayout()
        quantity_layout.addWidget(self.change_quantity_check)
        quantity_layout.addWidget(self.quantity_input)
        quantity_layout.addStretch()
        edit_layout.addLayout(quantity_layout)
        
        self.change_min_quantity_check = QCheckBox("Изменить минимальное количество")
        self.min_quantity_input = QSpinBox()
        self.min_quantity_input.setMinimum(0)
        self.min_quantity_input.setMaximum(999999)
        self.min_quantity_input.setEnabled(False)
        self.change_min_quantity_check.toggled.connect(self.min_quantity_input.setEnabled)
        min_quantity_layout = QHBoxLayout()
        min_quantity_layout.addWidget(self.change_min_quantity_check)
        min_quantity_layout.addWidget(self.min_quantity_input)
        min_quantity_layout.addStretch()
        edit_layout.addLayout(min_quantity_layout)
        
        self.change_category_check = QCheckBox("Изменить категорию")
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        self.category_combo.setInsertPolicy(QComboBox.NoInsert)
        self.load_categories()
        self.category_combo.setEnabled(False)
        self.change_category_check.toggled.connect(self.category_combo.setEnabled)
        category_layout = QHBoxLayout()
        category_layout.addWidget(self.change_category_check)
        category_layout.addWidget(self.category_combo)
        edit_layout.addLayout(category_layout)
        
        edit_group.setLayout(edit_layout)
        layout.addWidget(edit_group)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        apply_btn = QPushButton("Применить")
        apply_btn.clicked.connect(self.apply_changes)
        apply_btn.setStyleSheet("padding: 8px; font-size: 12px;")
        buttons_layout.addWidget(apply_btn)
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("padding: 8px; font-size: 12px;")
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_categories(self):
        if not self.db:
            return
        categories = self.db.get_categories_tree()
        self.category_combo.clear()
        
        for cat in categories:
            if cat.get('parent_id') is None:
                display_name = cat['name']
                self.category_combo.addItem(display_name, cat['id'])
            else:
                path = self.db.get_category_path(cat['id'])
                display_name = " > ".join([c['name'] for c in path])
                self.category_combo.addItem(display_name, cat['id'])
    
    def apply_changes(self):
        has_changes = (
            self.change_price_check.isChecked() or
            self.change_quantity_check.isChecked() or
            self.change_min_quantity_check.isChecked() or
            self.change_category_check.isChecked()
        )
        
        if not has_changes:
            QMessageBox.warning(self, "Предупреждение", "Не выбрано ни одного изменения")
            return
        
        updated_count = 0
        errors = []
        
        for product_id in self.selected_ids:
            product = self.db.get_product(product_id)
            if not product:
                errors.append(f"Товар ID {product_id} не найден")
                continue
            
            name = product['name']
            description = product.get('description', '')
            price = product['price']
            quantity = product['quantity']
            category = product.get('category', '')
            min_quantity = product.get('min_quantity', 0)
            
            if self.change_price_check.isChecked():
                price = self.price_input.value()
            
            if self.change_quantity_check.isChecked():
                quantity_change = self.quantity_input.value()
                new_quantity = quantity + quantity_change
                if new_quantity < 0:
                    new_quantity = 0
                quantity = new_quantity
            
            if self.change_min_quantity_check.isChecked():
                min_quantity = self.min_quantity_input.value()
            
            category_id = None
            if self.change_category_check.isChecked():
                category = self.category_combo.currentText().strip()
                category_id = self.category_combo.currentData()
                if not category_id and category:
                    cat = self.db.get_category_by_name(category)
                    if cat:
                        category_id = cat['id']
            
            try:
                self.db.update_product(
                    product_id,
                    name,
                    description,
                    price,
                    quantity,
                    category,
                    min_quantity,
                    category_id
                )
                updated_count += 1
            except Exception as e:
                errors.append(f"Товар '{product['name']}': {str(e)}")
        
        if errors:
            error_msg = f"Обновлено: {updated_count} из {len(self.selected_ids)}\n\nОшибки:\n" + "\n".join(errors[:10])
            if len(errors) > 10:
                error_msg += f"\n... и еще {len(errors) - 10} ошибок"
            QMessageBox.warning(self, "Результат", error_msg)
        else:
            QMessageBox.information(self, "Успех", f"Изменения применены к {updated_count} товарам")
        
        if updated_count > 0:
            self.accept()

