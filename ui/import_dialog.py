from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QMessageBox,
                             QFileDialog, QGroupBox, QTextEdit, QCheckBox)
from PyQt5.QtCore import Qt
from core.import_manager import ImportManager


class ImportDialog(QDialog):
    def __init__(self, import_manager: ImportManager, parent=None):
        super().__init__(parent)
        self.import_manager = import_manager
        self.products_to_import = []
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("📥 Импорт товаров")
        self.setModal(True)
        self.setMinimumWidth(900)
        self.setMinimumHeight(700)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title = QLabel("📥 Импорт товаров")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #0f172a;
            padding: 15px 0;
            letter-spacing: -0.5px;
        """)
        layout.addWidget(title)
        
        file_group = QGroupBox("📁 Выбор файла")
        file_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        file_layout = QHBoxLayout()
        
        self.file_label = QLabel("📄 Файл не выбран")
        self.file_label.setStyleSheet("""
            font-size: 12px;
            color: #64748b;
            padding: 10px;
            background-color: #f8fafc;
            border: 2px dashed #cbd5e1;
            border-radius: 6px;
        """)
        file_layout.addWidget(self.file_label)
        
        select_file_btn = QPushButton("📂 Выбрать CSV файл")
        select_file_btn.clicked.connect(self.select_file)
        select_file_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #818cf8, stop:1 #6366f1);
            }
        """)
        file_layout.addWidget(select_file_btn)
        
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        preview_group = QGroupBox("👁️ Предпросмотр")
        preview_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        preview_layout = QVBoxLayout()
        
        self.preview_table = QTableWidget()
        self.preview_table.setColumnCount(6)
        self.preview_table.setHorizontalHeaderLabels([
            "📦 Название", "📝 Описание", "💰 Цена", "📊 Количество", "⚠️ Мин. количество", "🏷️ Категория"
        ])
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        self.preview_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.preview_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.preview_table.setShowGrid(False)
        self.preview_table.verticalHeader().setVisible(False)
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setStyleSheet("""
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
        preview_layout.addWidget(self.preview_table)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)
        
        errors_group = QGroupBox("⚠️ Ошибки валидации")
        errors_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        errors_layout = QVBoxLayout()
        
        self.errors_text = QTextEdit()
        self.errors_text.setMaximumHeight(100)
        self.errors_text.setReadOnly(True)
        self.errors_text.setStyleSheet("""
            QTextEdit {
                padding: 10px;
                border: 2px solid #fee2e2;
                border-radius: 6px;
                background-color: #fef2f2;
                color: #991b1b;
                font-size: 11px;
            }
        """)
        errors_layout.addWidget(self.errors_text)
        
        errors_group.setLayout(errors_layout)
        layout.addWidget(errors_group)
        
        options_group = QGroupBox("⚙️ Параметры импорта")
        options_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        options_layout = QVBoxLayout()
        
        self.skip_errors_check = QCheckBox("✅ Пропускать ошибки и продолжать импорт")
        self.skip_errors_check.setChecked(True)
        self.skip_errors_check.setStyleSheet("""
            QCheckBox {
                font-size: 13px;
                padding: 8px;
            }
        """)
        options_layout.addWidget(self.skip_errors_check)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        cancel_btn = QPushButton("❌ Отмена")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet("""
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
        buttons_layout.addWidget(cancel_btn)
        
        import_btn = QPushButton("📥 Импортировать")
        import_btn.clicked.connect(self.import_products)
        import_btn.setEnabled(False)
        self.import_btn = import_btn
        import_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                padding: 10px 24px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 12px;
            }
            QPushButton:hover:enabled {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34d399, stop:1 #10b981);
            }
            QPushButton:disabled {
                background-color: #e2e8f0;
                color: #94a3b8;
            }
        """)
        buttons_layout.addWidget(import_btn)
        
        layout.addLayout(buttons_layout)
    
    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите CSV файл",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.file_label.setText(f"📄 {file_path}")
            self.file_label.setStyleSheet("""
                font-size: 12px;
                color: #059669;
                padding: 10px;
                background-color: #ecfdf5;
                border: 2px solid #10b981;
                border-radius: 6px;
                font-weight: 600;
            """)
            self.load_preview(file_path)
    
    def load_preview(self, file_path: str):
        is_valid, errors = self.import_manager.validate_csv_file(file_path)
        
        if not is_valid:
            QMessageBox.warning(self, "Ошибка", "\n".join(errors))
            return
        
        self.products_to_import, errors = self.import_manager.parse_csv_products(file_path)
        
        if errors:
            self.errors_text.setText("\n".join(errors))
        else:
            self.errors_text.clear()
        
        self.preview_table.setRowCount(len(self.products_to_import))
        
        for row, product in enumerate(self.products_to_import):
            self.preview_table.setItem(row, 0, QTableWidgetItem(product['name']))
            self.preview_table.setItem(row, 1, QTableWidgetItem(product['description']))
            self.preview_table.setItem(row, 2, QTableWidgetItem(f"{product['price']:.2f} руб."))
            self.preview_table.setItem(row, 3, QTableWidgetItem(str(product['quantity'])))
            self.preview_table.setItem(row, 4, QTableWidgetItem(str(product['min_quantity'])))
            self.preview_table.setItem(row, 5, QTableWidgetItem(product['category']))
        
        self.preview_table.resizeColumnsToContents()
        
        if self.products_to_import:
            self.import_btn.setEnabled(True)
            self.errors_text.append(f"\nНайдено товаров для импорта: {len(self.products_to_import)}")
        else:
            self.import_btn.setEnabled(False)
    
    def import_products(self):
        if not self.products_to_import:
            QMessageBox.warning(self, "Предупреждение", "Нет товаров для импорта")
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Импортировать {len(self.products_to_import)} товаров?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            skip_errors = self.skip_errors_check.isChecked()
            imported, errors = self.import_manager.import_products(
                self.products_to_import,
                skip_errors
            )
            
            if errors:
                error_msg = f"Импортировано: {imported}\n\nОшибки:\n" + "\n".join(errors)
                QMessageBox.warning(self, "Результат импорта", error_msg)
            else:
                QMessageBox.information(self, "Успех", f"Успешно импортировано {imported} товаров")
            
            if imported > 0:
                self.accept()

