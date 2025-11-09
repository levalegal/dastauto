from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget,
                             QTableWidgetItem, QPushButton, QLabel, QLineEdit,
                             QTextEdit, QMessageBox, QGroupBox, QFormLayout,
                             QHeaderView)
from PyQt5.QtCore import Qt


class SupplierDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        self.load_suppliers()
    
    def init_ui(self):
        self.setWindowTitle("🚚 Управление поставщиками")
        self.setModal(True)
        self.setMinimumWidth(1000)
        self.setMinimumHeight(700)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title = QLabel("🚚 Управление поставщиками")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #0f172a;
            padding: 15px 0;
            letter-spacing: -0.5px;
        """)
        layout.addWidget(title)
        
        form_group = QGroupBox("➕ Добавить/Редактировать поставщика")
        form_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название поставщика")
        self.name_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("🏢 Название:*", self.name_input)
        
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+7 (XXX) XXX-XX-XX")
        self.phone_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("📞 Телефон:", self.phone_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@example.com")
        self.email_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("📧 Email:", self.email_input)
        
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(60)
        self.address_input.setPlaceholderText("Введите адрес поставщика")
        self.address_input.setStyleSheet("""
            QTextEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("📍 Адрес:", self.address_input)
        
        self.contact_info_input = QTextEdit()
        self.contact_info_input.setMaximumHeight(60)
        self.contact_info_input.setPlaceholderText("Дополнительная контактная информация")
        self.contact_info_input.setStyleSheet("""
            QTextEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_layout.addRow("ℹ️ Контактная информация:", self.contact_info_input)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        buttons_layout = QHBoxLayout()
        self.add_btn = QPushButton("➕ Добавить")
        self.add_btn.clicked.connect(self.add_supplier)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34d399, stop:1 #10b981);
            }
        """)
        buttons_layout.addWidget(self.add_btn)
        
        self.update_btn = QPushButton("✏️ Обновить")
        self.update_btn.clicked.connect(self.update_supplier)
        self.update_btn.setEnabled(False)
        self.update_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover:enabled {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #818cf8, stop:1 #6366f1);
            }
            QPushButton:disabled {
                background-color: #e2e8f0;
                color: #94a3b8;
            }
        """)
        buttons_layout.addWidget(self.update_btn)
        
        self.delete_btn = QPushButton("🗑️ Удалить")
        self.delete_btn.clicked.connect(self.delete_supplier)
        self.delete_btn.setEnabled(False)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover:enabled {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f87171, stop:1 #ef4444);
            }
            QPushButton:disabled {
                background-color: #e2e8f0;
                color: #94a3b8;
            }
        """)
        buttons_layout.addWidget(self.delete_btn)
        
        self.clear_btn = QPushButton("🔄 Очистить")
        self.clear_btn.clicked.connect(self.clear_form)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #475569;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
            }
        """)
        buttons_layout.addWidget(self.clear_btn)
        
        buttons_layout.addStretch()
        layout.addLayout(buttons_layout)
        
        table_label = QLabel("📋 Список поставщиков:")
        table_label.setStyleSheet("font-weight: 600; font-size: 14px; color: #475569; padding: 5px 0;")
        layout.addWidget(table_label)
        
        self.suppliers_table = QTableWidget()
        self.suppliers_table.setColumnCount(6)
        self.suppliers_table.setHorizontalHeaderLabels([
            "🆔 ID", "🏢 Название", "📞 Телефон", "📧 Email", "📍 Адрес", "ℹ️ Контактная информация"
        ])
        self.suppliers_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.suppliers_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.suppliers_table.setSelectionMode(QTableWidget.SingleSelection)
        self.suppliers_table.itemDoubleClicked.connect(self.load_supplier_to_form)
        self.suppliers_table.itemSelectionChanged.connect(self.on_selection_changed)
        self.suppliers_table.horizontalHeader().setStretchLastSection(True)
        self.suppliers_table.setShowGrid(False)
        self.suppliers_table.verticalHeader().setVisible(False)
        self.suppliers_table.setAlternatingRowColors(True)
        self.suppliers_table.setStyleSheet("""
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
        layout.addWidget(self.suppliers_table)
        
        close_layout = QHBoxLayout()
        close_layout.addStretch()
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
        close_layout.addWidget(close_btn)
        layout.addLayout(close_layout)
        
        self.current_supplier_id = None
    
    def load_suppliers(self):
        suppliers = self.db.get_suppliers()
        self.suppliers_table.setRowCount(len(suppliers))
        
        for row, supplier in enumerate(suppliers):
            self.suppliers_table.setItem(row, 0, QTableWidgetItem(str(supplier['id'])))
            self.suppliers_table.setItem(row, 1, QTableWidgetItem(supplier.get('name', '')))
            self.suppliers_table.setItem(row, 2, QTableWidgetItem(supplier.get('phone', '')))
            self.suppliers_table.setItem(row, 3, QTableWidgetItem(supplier.get('email', '')))
            self.suppliers_table.setItem(row, 4, QTableWidgetItem(supplier.get('address', '')))
            self.suppliers_table.setItem(row, 5, QTableWidgetItem(supplier.get('contact_info', '')))
        
        self.suppliers_table.resizeColumnsToContents()
    
    def on_selection_changed(self):
        selected = self.suppliers_table.selectedItems()
        has_selection = len(selected) > 0
        self.update_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
    
    def load_supplier_to_form(self):
        current_row = self.suppliers_table.currentRow()
        if current_row < 0:
            return
        
        supplier_id = int(self.suppliers_table.item(current_row, 0).text())
        supplier = self.db.get_supplier(supplier_id)
        if not supplier:
            return
        
        self.current_supplier_id = supplier_id
        self.name_input.setText(supplier.get('name', ''))
        self.phone_input.setText(supplier.get('phone', ''))
        self.email_input.setText(supplier.get('email', ''))
        self.address_input.setPlainText(supplier.get('address', ''))
        self.contact_info_input.setPlainText(supplier.get('contact_info', ''))
        
        self.add_btn.setEnabled(False)
        self.update_btn.setEnabled(True)
    
    def clear_form(self):
        self.current_supplier_id = None
        self.name_input.clear()
        self.phone_input.clear()
        self.email_input.clear()
        self.address_input.clear()
        self.contact_info_input.clear()
        self.add_btn.setEnabled(True)
        self.update_btn.setEnabled(False)
        self.suppliers_table.clearSelection()
    
    def validate_input(self) -> bool:
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка валидации", "Название поставщика обязательно для заполнения")
            self.name_input.setFocus()
            return False
        
        if len(name) > 200:
            QMessageBox.warning(self, "Ошибка валидации", "Название поставщика не должно превышать 200 символов")
            self.name_input.setFocus()
            return False
        
        email = self.email_input.text().strip()
        if email and '@' not in email:
            QMessageBox.warning(self, "Ошибка валидации", "Неверный формат email")
            self.email_input.setFocus()
            return False
        
        return True
    
    def add_supplier(self):
        if not self.validate_input():
            return
        
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        address = self.address_input.toPlainText().strip()
        contact_info = self.contact_info_input.toPlainText().strip()
        
        try:
            self.db.add_supplier(name, contact_info, phone, email, address)
            QMessageBox.information(self, "Успех", "Поставщик успешно добавлен")
            self.clear_form()
            self.load_suppliers()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении поставщика: {str(e)}")
    
    def update_supplier(self):
        if not self.current_supplier_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите поставщика для редактирования")
            return
        
        if not self.validate_input():
            return
        
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        address = self.address_input.toPlainText().strip()
        contact_info = self.contact_info_input.toPlainText().strip()
        
        try:
            self.db.update_supplier(self.current_supplier_id, name, contact_info, phone, email, address)
            QMessageBox.information(self, "Успех", "Поставщик успешно обновлен")
            self.clear_form()
            self.load_suppliers()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при обновлении поставщика: {str(e)}")
    
    def delete_supplier(self):
        current_row = self.suppliers_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Предупреждение", "Выберите поставщика для удаления")
            return
        
        supplier_id = int(self.suppliers_table.item(current_row, 0).text())
        supplier = self.db.get_supplier(supplier_id)
        if not supplier:
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы уверены, что хотите удалить поставщика '{supplier['name']}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_supplier(supplier_id)
                QMessageBox.information(self, "Успех", "Поставщик успешно удален")
                self.clear_form()
                self.load_suppliers()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении поставщика: {str(e)}")

