from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QMessageBox, QGroupBox, QRadioButton,
                             QButtonGroup, QFileDialog, QComboBox)
from PyQt5.QtCore import Qt
from core.export import ExportManager
from datetime import datetime
import os


class ExportDialog(QDialog):
    def __init__(self, export_manager: ExportManager, parent=None):
        super().__init__(parent)
        self.export_manager = export_manager
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("📤 Экспорт данных")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title = QLabel("📤 Экспорт данных")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #0f172a;
            padding: 15px 0;
            letter-spacing: -0.5px;
        """)
        layout.addWidget(title)
        
        export_group = QGroupBox("📋 Выберите данные для экспорта")
        export_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        export_layout = QVBoxLayout()
        export_layout.setSpacing(10)
        
        self.button_group = QButtonGroup(self)
        
        self.products_radio = QRadioButton("📦 Товары")
        self.products_radio.setChecked(True)
        self.products_radio.setStyleSheet("""
            QRadioButton {
                font-size: 13px;
                padding: 8px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        self.button_group.addButton(self.products_radio, 1)
        export_layout.addWidget(self.products_radio)
        
        self.purchases_radio = QRadioButton("🛒 История покупок")
        self.purchases_radio.setStyleSheet("""
            QRadioButton {
                font-size: 13px;
                padding: 8px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        self.button_group.addButton(self.purchases_radio, 2)
        export_layout.addWidget(self.purchases_radio)
        
        self.all_radio = QRadioButton("📊 Все данные")
        self.all_radio.setStyleSheet("""
            QRadioButton {
                font-size: 13px;
                padding: 8px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        self.button_group.addButton(self.all_radio, 3)
        export_layout.addWidget(self.all_radio)
        
        export_group.setLayout(export_layout)
        layout.addWidget(export_group)
        
        format_group = QGroupBox("📄 Формат экспорта")
        format_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: 600;
                margin-top: 10px;
                padding-top: 20px;
            }
        """)
        format_layout = QVBoxLayout()
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["CSV", "PDF"])
        self.format_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        format_layout.addWidget(self.format_combo)
        
        format_group.setLayout(format_layout)
        layout.addWidget(format_group)
        
        layout.addStretch()
        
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
        
        export_btn = QPushButton("📤 Экспортировать")
        export_btn.clicked.connect(self.export_data)
        export_btn.setStyleSheet("""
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
        """)
        buttons_layout.addWidget(export_btn)
        
        layout.addLayout(buttons_layout)
    
    def export_data(self):
        try:
            export_format = self.format_combo.currentText()
            
            if self.products_radio.isChecked():
                if export_format == "CSV":
                    file_path, _ = QFileDialog.getSaveFileName(
                        self,
                        "Сохранить товары",
                        f"products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        "CSV Files (*.csv);;All Files (*)"
                    )
                    if file_path:
                        self.export_manager.export_products_to_csv(file_path)
                        QMessageBox.information(self, "Успех", f"Товары экспортированы в:\n{file_path}")
                        self.accept()
                else:
                    file_path, _ = QFileDialog.getSaveFileName(
                        self,
                        "Сохранить товары",
                        f"products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        "PDF Files (*.pdf);;All Files (*)"
                    )
                    if file_path:
                        products = self.export_manager.db.get_all_products(include_deleted=self.export_manager.include_deleted)
                        self.export_manager.export_report_to_pdf(file_path, "products", products=products)
                        QMessageBox.information(self, "Успех", f"Товары экспортированы в PDF:\n{file_path}")
                        self.accept()
            
            elif self.purchases_radio.isChecked():
                if export_format == "CSV":
                    file_path, _ = QFileDialog.getSaveFileName(
                        self,
                        "Сохранить историю покупок",
                        f"purchases_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        "CSV Files (*.csv);;All Files (*)"
                    )
                    if file_path:
                        self.export_manager.export_purchases_to_csv(file_path)
                        QMessageBox.information(self, "Успех", f"История покупок экспортирована в:\n{file_path}")
                        self.accept()
                else:
                    file_path, _ = QFileDialog.getSaveFileName(
                        self,
                        "Сохранить историю покупок",
                        f"purchases_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        "PDF Files (*.pdf);;All Files (*)"
                    )
                    if file_path:
                        purchases = self.export_manager.db.get_purchase_history(limit=10000)
                        self.export_manager.export_report_to_pdf(file_path, "purchases", purchases=purchases)
                        QMessageBox.information(self, "Успех", f"История покупок экспортирована в PDF:\n{file_path}")
                        self.accept()
            
            elif self.all_radio.isChecked():
                if export_format == "CSV":
                    directory = QFileDialog.getExistingDirectory(
                        self,
                        "Выберите папку для сохранения"
                    )
                    if directory:
                        files = self.export_manager.export_all_to_csv(directory)
                        msg = "Данные экспортированы:\n\n"
                        msg += f"Товары: {os.path.basename(files['products'])}\n"
                        msg += f"Покупки: {os.path.basename(files['purchases'])}"
                        QMessageBox.information(self, "Успех", msg)
                        self.accept()
                else:
                    directory = QFileDialog.getExistingDirectory(
                        self,
                        "Выберите папку для сохранения"
                    )
                    if directory:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        products_file = os.path.join(directory, f"products_{timestamp}.pdf")
                        purchases_file = os.path.join(directory, f"purchases_{timestamp}.pdf")
                        
                        products = self.export_manager.db.get_all_products(include_deleted=self.export_manager.include_deleted)
                        purchases = self.export_manager.db.get_purchase_history(limit=10000)
                        
                        self.export_manager.export_report_to_pdf(products_file, "products", products=products)
                        self.export_manager.export_report_to_pdf(purchases_file, "purchases", purchases=purchases)
                        
                        msg = "Данные экспортированы в PDF:\n\n"
                        msg += f"Товары: {os.path.basename(products_file)}\n"
                        msg += f"Покупки: {os.path.basename(purchases_file)}"
                        QMessageBox.information(self, "Успех", msg)
                        self.accept()
        
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте: {str(e)}")

