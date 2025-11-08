import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QListWidget, QListWidgetItem, QMessageBox,
                             QFileDialog, QGroupBox, QLineEdit)
from PyQt5.QtCore import Qt
from core.backup import BackupManager
from datetime import datetime
import shutil


class BackupDialog(QDialog):
    def __init__(self, backup_manager: BackupManager, parent=None):
        super().__init__(parent)
        self.backup_manager = backup_manager
        self.init_ui()
        self.load_backups()
    
    def init_ui(self):
        self.setWindowTitle("Резервное копирование")
        self.setModal(True)
        self.setMinimumWidth(600)
        self.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        create_group = QGroupBox("Создать резервную копию")
        create_layout = QVBoxLayout()
        
        create_btn = QPushButton("Создать резервную копию")
        create_btn.clicked.connect(self.create_backup)
        create_layout.addWidget(create_btn)
        
        create_group.setLayout(create_layout)
        layout.addWidget(create_group)
        
        restore_group = QGroupBox("Восстановить из резервной копии")
        restore_layout = QVBoxLayout()
        
        self.backup_list = QListWidget()
        self.backup_list.setSelectionMode(QListWidget.SingleSelection)
        restore_layout.addWidget(self.backup_list)
        
        restore_btn = QPushButton("Восстановить выбранную копию")
        restore_btn.clicked.connect(self.restore_backup)
        restore_layout.addWidget(restore_btn)
        
        import_btn = QPushButton("Импортировать копию из файла")
        import_btn.clicked.connect(self.import_backup)
        restore_layout.addWidget(import_btn)
        
        delete_btn = QPushButton("Удалить выбранную копию")
        delete_btn.clicked.connect(self.delete_backup)
        restore_layout.addWidget(delete_btn)
        
        restore_group.setLayout(restore_layout)
        layout.addWidget(restore_group)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_backups(self):
        self.backup_list.clear()
        backups = self.backup_manager.list_backups()
        for backup in backups:
            size_mb = backup['size'] / (1024 * 1024)
            date_str = backup['created'].strftime("%d.%m.%Y %H:%M:%S")
            item_text = f"{backup['name']} ({size_mb:.2f} MB) - {date_str}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, backup['path'])
            self.backup_list.addItem(item)
    
    def create_backup(self):
        try:
            backup_path = self.backup_manager.create_backup()
            QMessageBox.information(self, "Успех", f"Резервная копия создана:\n{backup_path}")
            self.load_backups()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при создании копии: {str(e)}")
    
    def restore_backup(self):
        current_item = self.backup_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Предупреждение", "Выберите резервную копию для восстановления")
            return
        
        backup_path = current_item.data(Qt.UserRole)
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Восстановление заменит текущую базу данных. Продолжить?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.backup_manager.restore_backup(backup_path)
                QMessageBox.information(self, "Успех", "База данных восстановлена из резервной копии")
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при восстановлении: {str(e)}")
    
    def import_backup(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите файл резервной копии",
            "",
            "Database Files (*.db);;All Files (*)"
        )
        
        if file_path:
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_name = f"imported_backup_{timestamp}.db"
                backup_path = os.path.join(self.backup_manager.backup_dir, backup_name)
                shutil.copy2(file_path, backup_path)
                QMessageBox.information(self, "Успех", f"Копия импортирована:\n{backup_path}")
                self.load_backups()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при импорте: {str(e)}")
    
    def delete_backup(self):
        current_item = self.backup_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Предупреждение", "Выберите резервную копию для удаления")
            return
        
        backup_path = current_item.data(Qt.UserRole)
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите удалить эту резервную копию?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.backup_manager.delete_backup(backup_path)
                QMessageBox.information(self, "Успех", "Резервная копия удалена")
                self.load_backups()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении: {str(e)}")

