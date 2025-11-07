from PyQt5.QtCore import QSettings, QPropertyAnimation, QEasingCurve, QPoint
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont, QFontDatabase


class ThemeManager:
    def __init__(self):
        self.settings = QSettings("Moydodyr", "ProductManager")
        self.current_theme = self.settings.value("theme", "light")
        self.load_fonts()
        self.colors = self.get_color_palette()
    
    def load_fonts(self):
        font_db = QFontDatabase()
        app = QApplication.instance()
        
        default_font = QFont("Segoe UI", 10)
        default_font.setHintingPreference(QFont.PreferFullHinting)
        app.setFont(default_font)
    
    def get_color_palette(self):
        if self.current_theme == "dark":
            return {
                'primary': '#6366f1',
                'primary_dark': '#4f46e5',
                'primary_light': '#818cf8',
                'secondary': '#8b5cf6',
                'accent': '#ec4899',
                'success': '#10b981',
                'warning': '#f59e0b',
                'error': '#ef4444',
                'info': '#3b82f6',
                'background': '#0f172a',
                'surface': '#1e293b',
                'surface_light': '#334155',
                'text_primary': '#f1f5f9',
                'text_secondary': '#cbd5e1',
                'border': '#475569',
                'hover': '#334155',
                'shadow': 'rgba(0, 0, 0, 0.3)'
            }
        else:
            return {
                'primary': '#6366f1',
                'primary_dark': '#4f46e5',
                'primary_light': '#818cf8',
                'secondary': '#8b5cf6',
                'accent': '#ec4899',
                'success': '#10b981',
                'warning': '#f59e0b',
                'error': '#ef4444',
                'info': '#3b82f6',
                'background': '#ffffff',
                'surface': '#f8fafc',
                'surface_light': '#f1f5f9',
                'text_primary': '#0f172a',
                'text_secondary': '#64748b',
                'border': '#e2e8f0',
                'hover': '#f1f5f9',
                'shadow': 'rgba(0, 0, 0, 0.1)'
            }
    
    def apply_theme(self, theme: str = None):
        if theme is None:
            theme = self.current_theme
        
        self.current_theme = theme
        self.settings.setValue("theme", theme)
        self.colors = self.get_color_palette()
        
        if theme == "dark":
            self.apply_dark_theme()
        else:
            self.apply_light_theme()
    
    def apply_light_theme(self):
        c = self.colors
        style = f"""
        * {{
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        
        QMainWindow {{
            background-color: {c['background']};
        }}
        
        QWidget {{
            background-color: {c['background']};
            color: {c['text_primary']};
        }}
        
        QTableWidget {{
            background-color: {c['background']};
            alternate-background-color: {c['surface_light']};
            gridline-color: {c['border']};
            border: 1px solid {c['border']};
            border-radius: 8px;
            selection-background-color: {c['primary_light']};
            selection-color: white;
        }}
        
        QTableWidget::item {{
            padding: 8px;
            border: none;
        }}
        
        QTableWidget::item:selected {{
            background-color: {c['primary']};
            color: #000000;
        }}
        
        QTableWidget::item:hover {{
            background-color: {c['hover']};
        }}
        
        QHeaderView::section {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['surface']}, stop:1 {c['surface_light']});
            color: {c['text_primary']};
            padding: 10px;
            border: none;
            border-bottom: 2px solid {c['primary']};
            font-weight: 600;
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary']}, stop:1 {c['primary_dark']});
            color: #000000;
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-weight: 600;
            font-size: 11px;
            min-height: 36px;
        }}
        
        QPushButton:hover {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary_light']}, stop:1 {c['primary']});
            color: #000000;
            transform: translateY(-1px);
        }}
        
        QPushButton:pressed {{
            background: {c['primary_dark']};
            color: #000000;
            padding-top: 11px;
            padding-bottom: 9px;
        }}
        
        QPushButton:disabled {{
            background-color: {c['border']};
            color: {c['text_secondary']};
        }}
        
        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
            background-color: {c['background']};
            color: {c['text_primary']};
            border: 2px solid {c['border']};
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 11px;
            selection-background-color: {c['primary_light']};
        }}
        
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
            border: 2px solid {c['primary']};
            background-color: white;
        }}
        
        QLineEdit:hover, QTextEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{
            border: 2px solid {c['primary_light']};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        
        QComboBox::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 5px solid {c['text_secondary']};
            width: 0;
            height: 0;
        }}
        
        QGroupBox {{
            border: 2px solid {c['border']};
            border-radius: 10px;
            margin-top: 15px;
            padding-top: 15px;
            font-weight: 600;
            font-size: 12px;
            color: {c['text_primary']};
            background-color: {c['surface']};
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 15px;
            padding: 0 8px;
            background-color: {c['surface']};
            color: {c['primary']};
        }}
        
        QLabel {{
            color: {c['text_primary']};
            font-size: 11px;
        }}
        
        QMenuBar {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['surface']}, stop:1 {c['surface_light']});
            color: {c['text_primary']};
            padding: 4px;
            border-bottom: 2px solid {c['border']};
        }}
        
        QMenuBar::item {{
            padding: 8px 16px;
            border-radius: 4px;
        }}
        
        QMenuBar::item:selected {{
            background-color: {c['primary_light']};
            color: #000000;
        }}
        
        QMenu {{
            background-color: {c['background']};
            color: {c['text_primary']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 4px;
        }}
        
        QMenu::item {{
            padding: 8px 24px;
            border-radius: 4px;
        }}
        
        QMenu::item:selected {{
            background-color: {c['primary']};
            color: #000000;
        }}
        
        QCheckBox {{
            spacing: 8px;
            color: {c['text_primary']};
        }}
        
        QCheckBox::indicator {{
            width: 18px;
            height: 18px;
            border: 2px solid {c['border']};
            border-radius: 4px;
            background-color: {c['background']};
        }}
        
        QCheckBox::indicator:checked {{
            background-color: {c['primary']};
            border-color: {c['primary']};
        }}
        
        QCheckBox::indicator:hover {{
            border-color: {c['primary_light']};
        }}
        
        QDateEdit {{
            background-color: {c['background']};
            color: {c['text_primary']};
            border: 2px solid {c['border']};
            border-radius: 6px;
            padding: 8px 12px;
        }}
        
        QDateEdit:focus {{
            border: 2px solid {c['primary']};
        }}
        
        QScrollBar:vertical {{
            background: {c['surface']};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {c['border']};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {c['primary_light']};
        }}
        
        QScrollBar:horizontal {{
            background: {c['surface']};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: {c['border']};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background: {c['primary_light']};
        }}
        
        QMessageBox {{
            background-color: {c['background']};
            color: {c['text_primary']};
        }}
        
        QMessageBox QLabel {{
            color: {c['text_primary']};
            font-size: 13px;
            padding: 10px;
            min-width: 300px;
        }}
        
        QMessageBox QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary']}, stop:1 {c['primary_dark']});
            color: #000000;
            border: none;
            border-radius: 6px;
            padding: 10px 24px;
            font-weight: 600;
            font-size: 12px;
            min-width: 100px;
        }}
        
        QMessageBox QPushButton:hover {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary_light']}, stop:1 {c['primary']});
            color: #000000;
        }}
        
        QMessageBox QPushButton:pressed {{
            background: {c['primary_dark']};
            color: #000000;
        }}
        """
        QApplication.instance().setStyleSheet(style)
    
    def apply_dark_theme(self):
        c = self.colors
        style = f"""
        * {{
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        
        QMainWindow {{
            background-color: {c['background']};
        }}
        
        QWidget {{
            background-color: {c['background']};
            color: {c['text_primary']};
        }}
        
        QTableWidget {{
            background-color: {c['surface']};
            alternate-background-color: {c['surface_light']};
            gridline-color: {c['border']};
            border: 1px solid {c['border']};
            border-radius: 8px;
            selection-background-color: {c['primary_light']};
            selection-color: white;
        }}
        
        QTableWidget::item {{
            padding: 8px;
            border: none;
            color: {c['text_primary']};
        }}
        
        QTableWidget::item:selected {{
            background-color: {c['primary']};
            color: #000000;
        }}
        
        QTableWidget::item:hover {{
            background-color: {c['hover']};
        }}
        
        QHeaderView::section {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['surface_light']}, stop:1 {c['surface']});
            color: {c['text_primary']};
            padding: 10px;
            border: none;
            border-bottom: 2px solid {c['primary']};
            font-weight: 600;
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary']}, stop:1 {c['primary_dark']});
            color: white;
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-weight: 600;
            font-size: 11px;
            min-height: 36px;
        }}
        
        QPushButton:hover {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary_light']}, stop:1 {c['primary']});
        }}
        
        QPushButton:pressed {{
            background: {c['primary_dark']};
            padding-top: 11px;
            padding-bottom: 9px;
        }}
        
        QPushButton:disabled {{
            background-color: {c['border']};
            color: {c['text_secondary']};
        }}
        
        QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
            background-color: {c['surface']};
            color: {c['text_primary']};
            border: 2px solid {c['border']};
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 11px;
            selection-background-color: {c['primary_light']};
        }}
        
        QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
            border: 2px solid {c['primary']};
            background-color: {c['surface_light']};
        }}
        
        QLineEdit:hover, QTextEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QComboBox:hover {{
            border: 2px solid {c['primary_light']};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        
        QComboBox::down-arrow {{
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 5px solid {c['text_secondary']};
            width: 0;
            height: 0;
        }}
        
        QGroupBox {{
            border: 2px solid {c['border']};
            border-radius: 10px;
            margin-top: 15px;
            padding-top: 15px;
            font-weight: 600;
            font-size: 12px;
            color: {c['text_primary']};
            background-color: {c['surface']};
        }}
        
        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 15px;
            padding: 0 8px;
            background-color: {c['surface']};
            color: {c['primary']};
        }}
        
        QLabel {{
            color: {c['text_primary']};
            font-size: 11px;
        }}
        
        QMenuBar {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['surface']}, stop:1 {c['surface_light']});
            color: {c['text_primary']};
            padding: 4px;
            border-bottom: 2px solid {c['border']};
        }}
        
        QMenuBar::item {{
            padding: 8px 16px;
            border-radius: 4px;
        }}
        
        QMenuBar::item:selected {{
            background-color: {c['primary_light']};
            color: #000000;
        }}
        
        QMenu {{
            background-color: {c['surface']};
            color: {c['text_primary']};
            border: 1px solid {c['border']};
            border-radius: 6px;
            padding: 4px;
        }}
        
        QMenu::item {{
            padding: 8px 24px;
            border-radius: 4px;
        }}
        
        QMenu::item:selected {{
            background-color: {c['primary']};
            color: #000000;
        }}
        
        QCheckBox {{
            spacing: 8px;
            color: {c['text_primary']};
        }}
        
        QCheckBox::indicator {{
            width: 18px;
            height: 18px;
            border: 2px solid {c['border']};
            border-radius: 4px;
            background-color: {c['surface']};
        }}
        
        QCheckBox::indicator:checked {{
            background-color: {c['primary']};
            border-color: {c['primary']};
        }}
        
        QCheckBox::indicator:hover {{
            border-color: {c['primary_light']};
        }}
        
        QDateEdit {{
            background-color: {c['surface']};
            color: {c['text_primary']};
            border: 2px solid {c['border']};
            border-radius: 6px;
            padding: 8px 12px;
        }}
        
        QDateEdit:focus {{
            border: 2px solid {c['primary']};
        }}
        
        QScrollBar:vertical {{
            background: {c['surface']};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {c['border']};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {c['primary_light']};
        }}
        
        QScrollBar:horizontal {{
            background: {c['surface']};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: {c['border']};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background: {c['primary_light']};
        }}
        
        QMessageBox {{
            background-color: {c['surface']};
            color: {c['text_primary']};
        }}
        
        QMessageBox QLabel {{
            color: {c['text_primary']};
            font-size: 13px;
            padding: 10px;
            min-width: 300px;
        }}
        
        QMessageBox QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary']}, stop:1 {c['primary_dark']});
            color: #000000;
            border: none;
            border-radius: 6px;
            padding: 10px 24px;
            font-weight: 600;
            font-size: 12px;
            min-width: 100px;
        }}
        
        QMessageBox QPushButton:hover {{
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 {c['primary_light']}, stop:1 {c['primary']});
            color: #000000;
        }}
        
        QMessageBox QPushButton:pressed {{
            background: {c['primary_dark']};
            color: #000000;
        }}
        """
        QApplication.instance().setStyleSheet(style)
    
    def toggle_theme(self):
        if self.current_theme == "light":
            self.apply_theme("dark")
        else:
            self.apply_theme("light")
    
    def get_color(self, color_name: str) -> str:
        return self.colors.get(color_name, '#000000')

