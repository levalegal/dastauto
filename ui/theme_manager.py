from PyQt5.QtCore import QSettings
from PyQt5.QtWidgets import QApplication


class ThemeManager:
    def __init__(self):
        self.settings = QSettings("Moydodyr", "ProductManager")
        self.current_theme = self.settings.value("theme", "light")
    
    def apply_theme(self, theme: str = None):
        if theme is None:
            theme = self.current_theme
        
        self.current_theme = theme
        self.settings.setValue("theme", theme)
        
        if theme == "dark":
            self.apply_dark_theme()
        else:
            self.apply_light_theme()
    
    def apply_light_theme(self):
        style = """
        QMainWindow {
            background-color: #ffffff;
        }
        QTableWidget {
            background-color: #ffffff;
            alternate-background-color: #f5f5f5;
            gridline-color: #d0d0d0;
        }
        QPushButton {
            background-color: #e0e0e0;
            border: 1px solid #b0b0b0;
            border-radius: 4px;
            padding: 5px;
        }
        QPushButton:hover {
            background-color: #d0d0d0;
        }
        QPushButton:pressed {
            background-color: #c0c0c0;
        }
        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
            background-color: #ffffff;
            border: 1px solid #b0b0b0;
            border-radius: 3px;
            padding: 3px;
        }
        QGroupBox {
            border: 1px solid #b0b0b0;
            border-radius: 5px;
            margin-top: 10px;
            font-weight: bold;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
        """
        QApplication.instance().setStyleSheet(style)
    
    def apply_dark_theme(self):
        style = """
        QMainWindow {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QWidget {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QTableWidget {
            background-color: #3c3c3c;
            alternate-background-color: #353535;
            gridline-color: #555555;
            color: #ffffff;
        }
        QTableWidget::item {
            color: #ffffff;
        }
        QTableWidget::item:selected {
            background-color: #0078d4;
        }
        QHeaderView::section {
            background-color: #404040;
            color: #ffffff;
            padding: 5px;
            border: 1px solid #555555;
        }
        QPushButton {
            background-color: #404040;
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 4px;
            padding: 5px;
        }
        QPushButton:hover {
            background-color: #505050;
        }
        QPushButton:pressed {
            background-color: #353535;
        }
        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
            background-color: #3c3c3c;
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 3px;
            padding: 3px;
        }
        QGroupBox {
            border: 1px solid #555555;
            border-radius: 5px;
            margin-top: 10px;
            font-weight: bold;
            color: #ffffff;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
            color: #ffffff;
        }
        QLabel {
            color: #ffffff;
        }
        QMenuBar {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QMenuBar::item:selected {
            background-color: #404040;
        }
        QMenu {
            background-color: #3c3c3c;
            color: #ffffff;
        }
        QMenu::item:selected {
            background-color: #0078d4;
        }
        """
        QApplication.instance().setStyleSheet(style)
    
    def toggle_theme(self):
        if self.current_theme == "light":
            self.apply_theme("dark")
        else:
            self.apply_theme("light")

