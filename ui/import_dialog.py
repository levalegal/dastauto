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
        self.setWindowTitle("Импорт товаров")
        self.setModal(True)
        self.setMinimumWidth(800)
        self.setMinimumHeight(600)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        file_group = QGroupBox("Выбор файла")
        file_layout = QHBoxLayout()
        
        self.file_label = QLabel("Файл не выбран")
        file_layout.addWidget(self.file_label)
        
        select_file_btn = QPushButton("Выбрать CSV файл")
        select_file_btn.clicked.connect(self.select_file)
        file_layout.addWidget(select_file_btn)
        
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        preview_group = QGroupBox("Предпросмотр")
        preview_layout = QVBoxLayout()
        
        self.preview_table = QTableWidget()
        self.preview_table.setColumnCount(6)
        self.preview_table.setHorizontalHeaderLabels([
            "Название", "Описание", "Цена", "Количество", "Мин. количество", "Категория"
        ])
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        self.preview_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.preview_table.setSelectionBehavior(QTableWidget.SelectRows)
        preview_layout.addWidget(self.preview_table)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)
        
        errors_group = QGroupBox("Ошибки")
        errors_layout = QVBoxLayout()
        
        self.errors_text = QTextEdit()
        self.errors_text.setMaximumHeight(100)
        self.errors_text.setReadOnly(True)
        errors_layout.addWidget(self.errors_text)
        
        errors_group.setLayout(errors_layout)
        layout.addWidget(errors_group)
        
        options_group = QGroupBox("Параметры импорта")
        options_layout = QVBoxLayout()
        
        self.skip_errors_check = QCheckBox("Пропускать ошибки и продолжать импорт")
        self.skip_errors_check.setChecked(True)
        options_layout.addWidget(self.skip_errors_check)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        import_btn = QPushButton("Импортировать")
        import_btn.clicked.connect(self.import_products)
        import_btn.setEnabled(False)
        self.import_btn = import_btn
        buttons_layout.addWidget(import_btn)
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите CSV файл",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            self.file_label.setText(file_path)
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

