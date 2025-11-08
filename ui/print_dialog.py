from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTextEdit, QMessageBox, QGroupBox,
                             QRadioButton, QButtonGroup, QComboBox, QDateEdit,
                             QLineEdit, QSpinBox, QFormLayout)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtPrintSupport import QPrintDialog, QPrinter, QPrintPreviewDialog
from PyQt5.QtGui import QTextDocument
from core.print_manager import PrintManager
from datetime import datetime, timedelta


class PrintDialog(QDialog):
    def __init__(self, print_manager: PrintManager, db, parent=None):
        super().__init__(parent)
        self.print_manager = print_manager
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Печать отчетов")
        self.setModal(True)
        self.setMinimumWidth(700)
        self.setMinimumHeight(600)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        type_group = QGroupBox("Тип отчета")
        type_layout = QVBoxLayout()
        
        self.button_group = QButtonGroup(self)
        
        self.products_radio = QRadioButton("Отчет о товарах")
        self.products_radio.setChecked(True)
        self.products_radio.toggled.connect(self.on_type_changed)
        self.button_group.addButton(self.products_radio, 1)
        type_layout.addWidget(self.products_radio)
        
        self.purchases_radio = QRadioButton("Отчет о продажах")
        self.purchases_radio.toggled.connect(self.on_type_changed)
        self.button_group.addButton(self.purchases_radio, 2)
        type_layout.addWidget(self.purchases_radio)
        
        self.labels_radio = QRadioButton("Этикетки товаров")
        self.labels_radio.toggled.connect(self.on_type_changed)
        self.button_group.addButton(self.labels_radio, 3)
        type_layout.addWidget(self.labels_radio)
        
        self.receipt_radio = QRadioButton("Чек")
        self.receipt_radio.toggled.connect(self.on_type_changed)
        self.button_group.addButton(self.receipt_radio, 4)
        type_layout.addWidget(self.receipt_radio)
        
        self.invoice_radio = QRadioButton("Накладная")
        self.invoice_radio.toggled.connect(self.on_type_changed)
        self.button_group.addButton(self.invoice_radio, 5)
        type_layout.addWidget(self.invoice_radio)
        
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)
        

        self.params_group = QGroupBox("Параметры")
        self.params_layout = QFormLayout()
        self.params_group.setLayout(self.params_layout)
        self.params_group.setVisible(False)
        layout.addWidget(self.params_group)
        

        self.customer_name_input = QLineEdit()
        self.customer_address_input = QLineEdit()
        self.receipt_number_input = QSpinBox()
        self.receipt_number_input.setMinimum(1)
        self.receipt_number_input.setMaximum(999999)
        self.receipt_number_input.setValue(int(datetime.now().timestamp()) % 1000000)
        
        self.seller_name_input = QLineEdit("Мойдодыр")
        self.seller_address_input = QLineEdit()
        self.seller_inn_input = QLineEdit()
        

        self.date_from_input = QDateEdit()
        self.date_from_input.setDate(QDate.currentDate().addDays(-30))
        self.date_from_input.setCalendarPopup(True)
        self.date_to_input = QDateEdit()
        self.date_to_input.setDate(QDate.currentDate())
        self.date_to_input.setCalendarPopup(True)
        
        preview_group = QGroupBox("Предпросмотр")
        preview_layout = QVBoxLayout()
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setFontFamily("Courier")
        preview_layout.addWidget(self.preview_text)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)
        
        buttons_layout = QHBoxLayout()
        
        generate_btn = QPushButton("Сгенерировать")
        generate_btn.clicked.connect(self.generate_preview)
        buttons_layout.addWidget(generate_btn)
        
        print_btn = QPushButton("Печать")
        print_btn.clicked.connect(self.print_report)
        buttons_layout.addWidget(print_btn)
        
        buttons_layout.addStretch()
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
        
        self.on_type_changed()
        self.generate_preview()
    
    def on_type_changed(self):
        """Обновление интерфейса при смене типа отчета"""
        self.params_layout.clear()
        self.params_group.setVisible(False)
        
        if self.receipt_radio.isChecked():
            self.params_group.setVisible(True)
            self.params_layout.addRow("Номер чека:", self.receipt_number_input)
            self.params_layout.addRow("Клиент:", self.customer_name_input)
        
        elif self.invoice_radio.isChecked():
            self.params_group.setVisible(True)
            self.params_layout.addRow("Номер накладной:", self.receipt_number_input)
            self.params_layout.addRow("Покупатель:", self.customer_name_input)
            self.params_layout.addRow("Адрес покупателя:", self.customer_address_input)
            self.params_layout.addRow("Продавец:", self.seller_name_input)
            self.params_layout.addRow("Адрес продавца:", self.seller_address_input)
            self.params_layout.addRow("ИНН продавца:", self.seller_inn_input)
        
        elif self.purchases_radio.isChecked():
            self.params_group.setVisible(True)
            self.params_layout.addRow("Период с:", self.date_from_input)
            self.params_layout.addRow("Период по:", self.date_to_input)
    
    def generate_preview(self):
        try:
            if self.products_radio.isChecked():
                products = self.db.get_all_products()
                report = self.print_manager.generate_product_report(products)
                self.preview_text.setPlainText(report)
            
            elif self.purchases_radio.isChecked():

                date_from = self.date_from_input.date().toString("yyyy-MM-dd")
                date_to = self.date_to_input.date().toString("yyyy-MM-dd")
                
                purchases = self.db.get_purchase_history(limit=10000)

                filtered_purchases = []
                for purchase in purchases:
                    purchase_date = purchase.get('purchase_date', '')
                    if purchase_date:
                        try:
                            dt = datetime.fromisoformat(purchase_date.replace('Z', '+00:00'))
                            purchase_date_str = dt.strftime('%Y-%m-%d')
                            if date_from <= purchase_date_str <= date_to:
                                filtered_purchases.append(purchase)
                        except:
                            pass
                
                report = self.print_manager.generate_purchase_report(
                    filtered_purchases,
                    start_date=date_from,
                    end_date=date_to
                )
                self.preview_text.setPlainText(report)
            
            elif self.labels_radio.isChecked():
                products = self.db.get_all_products()
                labels = self.print_manager.generate_labels_batch(products[:10])
                self.preview_text.setPlainText(labels)
            
            elif self.receipt_radio.isChecked():

                purchases = self.db.get_purchase_history(limit=20)
                if not purchases:
                    QMessageBox.warning(self, "Предупреждение", "Нет данных о покупках для генерации чека")
                    return
                
                receipt = self.print_manager.generate_receipt(
                    purchases,
                    customer_name=self.customer_name_input.text(),
                    receipt_number=self.receipt_number_input.value()
                )
                self.preview_text.setPlainText(receipt)
            
            elif self.invoice_radio.isChecked():

                purchases = self.db.get_purchase_history(limit=20)
                if not purchases:
                    QMessageBox.warning(self, "Предупреждение", "Нет данных о покупках для генерации накладной")
                    return
                
                invoice = self.print_manager.generate_invoice(
                    purchases,
                    customer_name=self.customer_name_input.text(),
                    invoice_number=self.receipt_number_input.value(),
                    customer_address=self.customer_address_input.text(),
                    seller_name=self.seller_name_input.text(),
                    seller_address=self.seller_address_input.text(),
                    seller_inn=self.seller_inn_input.text()
                )
                self.preview_text.setPlainText(invoice)
        
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при генерации отчета: {str(e)}")
    
    def print_report(self):
        try:
            printer = QPrinter(QPrinter.HighResolution)
            printer.setPageSize(QPrinter.A4)
            
            print_dialog = QPrintDialog(printer, self)
            if print_dialog.exec_() == QPrintDialog.Accepted:
                document = QTextDocument()
                document.setPlainText(self.preview_text.toPlainText())
                document.print_(printer)
                QMessageBox.information(self, "Успех", "Документ отправлен на печать")
        
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при печати: {str(e)}")

