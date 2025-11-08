from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QMessageBox, QGroupBox, QCheckBox,
                             QSpinBox, QComboBox, QFormLayout)
from PyQt5.QtCore import Qt
from core.config import ConfigManager
from ui.theme_manager import ThemeManager


class SettingsDialog(QDialog):
    def __init__(self, config_manager: ConfigManager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.parent_window = parent
        self.theme_manager = ThemeManager()
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        self.setWindowTitle("Настройки")
        self.setModal(True)
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        backup_group = QGroupBox("Резервное копирование")
        backup_layout = QFormLayout()
        
        self.auto_backup_check = QCheckBox("Автоматическое резервное копирование")
        backup_layout.addRow(self.auto_backup_check)
        
        self.backup_interval = QSpinBox()
        self.backup_interval.setMinimum(1)
        self.backup_interval.setMaximum(30)
        self.backup_interval.setSuffix(" дней")
        backup_layout.addRow("Интервал:", self.backup_interval)
        
        backup_group.setLayout(backup_layout)
        layout.addWidget(backup_group)
        
        notifications_group = QGroupBox("Уведомления")
        notifications_layout = QFormLayout()
        
        self.low_stock_check = QCheckBox("Уведомления о низких остатках")
        notifications_layout.addRow(self.low_stock_check)
        
        self.popup_check = QCheckBox("Показывать всплывающие уведомления")
        notifications_layout.addRow(self.popup_check)
        
        notifications_group.setLayout(notifications_layout)
        layout.addWidget(notifications_group)
        
        table_group = QGroupBox("Таблица товаров")
        table_layout = QFormLayout()
        
        self.auto_resize_check = QCheckBox("Автоматическая ширина столбцов")
        table_layout.addRow(self.auto_resize_check)
        
        self.alternate_colors_check = QCheckBox("Чередование цветов строк")
        table_layout.addRow(self.alternate_colors_check)
        
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        export_group = QGroupBox("Экспорт/Импорт")
        export_layout = QFormLayout()
        
        self.include_deleted_check = QCheckBox("Включать удаленные товары в экспорт")
        export_layout.addRow(self.include_deleted_check)
        
        self.skip_errors_check_import = QCheckBox("Пропускать ошибки при импорте")
        export_layout.addRow(self.skip_errors_check_import)
        
        export_group.setLayout(export_layout)
        layout.addWidget(export_group)
        
        theme_group = QGroupBox("Тема оформления")
        theme_layout = QFormLayout()
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Светлая", "Темная"])
        theme_layout.addRow("Тема:", self.theme_combo)
        
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.save_settings)
        buttons_layout.addWidget(save_btn)
        
        reset_btn = QPushButton("Сбросить")
        reset_btn.clicked.connect(self.reset_settings)
        buttons_layout.addWidget(reset_btn)
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_settings(self):
        self.auto_backup_check.setChecked(
            self.config_manager.get('auto_backup.enabled', False)
        )
        self.backup_interval.setValue(
            self.config_manager.get('auto_backup.interval_days', 7)
        )
        self.low_stock_check.setChecked(
            self.config_manager.get('notifications.low_stock_enabled', True)
        )
        self.popup_check.setChecked(
            self.config_manager.get('notifications.show_popup', True)
        )
        self.auto_resize_check.setChecked(
            self.config_manager.get('table.auto_resize_columns', True)
        )
        self.alternate_colors_check.setChecked(
            self.config_manager.get('table.alternate_row_colors', True)
        )
        self.include_deleted_check.setChecked(
            self.config_manager.get('export.include_deleted', False)
        )
        self.skip_errors_check_import.setChecked(
            self.config_manager.get('import.skip_errors', True)
        )
        current_theme = self.config_manager.get('theme.current', 'light')
        self.theme_combo.setCurrentIndex(1 if current_theme == 'dark' else 0)
    
    def save_settings(self):
        self.config_manager.set('auto_backup.enabled', self.auto_backup_check.isChecked())
        self.config_manager.set('auto_backup.interval_days', self.backup_interval.value())
        self.config_manager.set('notifications.low_stock_enabled', self.low_stock_check.isChecked())
        self.config_manager.set('notifications.show_popup', self.popup_check.isChecked())
        self.config_manager.set('table.auto_resize_columns', self.auto_resize_check.isChecked())
        self.config_manager.set('table.alternate_row_colors', self.alternate_colors_check.isChecked())
        self.config_manager.set('export.include_deleted', self.include_deleted_check.isChecked())
        self.config_manager.set('import.skip_errors', self.skip_errors_check_import.isChecked())
        
        theme = "dark" if self.theme_combo.currentIndex() == 1 else "light"
        self.config_manager.set('theme.current', theme)
        self.theme_manager.apply_theme(theme)
        
        if self.parent_window:
            from core.export import ExportManager
            include_deleted = self.config_manager.get('export.include_deleted', False)
            self.parent_window.export_manager = ExportManager(self.parent_window.db, include_deleted=include_deleted)
        
        QMessageBox.information(self, "Успех", "Настройки сохранены")
        self.accept()
    
    def reset_settings(self):
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Сбросить все настройки к значениям по умолчанию?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.config_manager.reset_to_default()
            self.load_settings()
            QMessageBox.information(self, "Успех", "Настройки сброшены")

