from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QPushButton, QLineEdit, QTextEdit, QComboBox,
                             QMessageBox, QTreeWidget, QTreeWidgetItem, QLabel)
from PyQt5.QtCore import Qt
from core.database import Database


class CategoryDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.selected_category_id = None
        self.init_ui()
        self.load_categories()
    
    def init_ui(self):
        self.setWindowTitle("🏷️ Управление категориями")
        self.setGeometry(100, 100, 900, 650)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setLayout(layout)
        
        title = QLabel("🏷️ Управление категориями")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #0f172a;
            padding: 10px 0;
            letter-spacing: -0.5px;
        """)
        layout.addWidget(title)
        
        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)
        
        tree_layout = QVBoxLayout()
        tree_label = QLabel("📁 Категории:")
        tree_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #475569;")
        tree_layout.addWidget(tree_label)
        
        self.categories_tree = QTreeWidget()
        self.categories_tree.setHeaderLabels(["🏷️ Название", "📦 Товаров", "📝 Описание"])
        self.categories_tree.setColumnWidth(0, 250)
        self.categories_tree.setColumnWidth(1, 100)
        self.categories_tree.itemClicked.connect(self.on_category_selected)
        self.categories_tree.setStyleSheet("""
            QTreeWidget {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background-color: white;
                padding: 5px;
            }
            QTreeWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f1f5f9;
            }
            QTreeWidget::item:selected {
                background-color: #ede9fe;
                color: #6366f1;
            }
            QTreeWidget::item:hover {
                background-color: #f8fafc;
            }
        """)
        tree_layout.addWidget(self.categories_tree)
        
        tree_buttons = QHBoxLayout()
        self.add_btn = QPushButton("➕ Добавить")
        self.add_btn.clicked.connect(self.add_category)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34d399, stop:1 #10b981);
            }
        """)
        tree_buttons.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("✏️ Редактировать")
        self.edit_btn.clicked.connect(self.edit_category)
        tree_buttons.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("🗑️ Удалить")
        self.delete_btn.clicked.connect(self.delete_category)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f87171, stop:1 #ef4444);
            }
        """)
        tree_buttons.addWidget(self.delete_btn)
        
        tree_buttons.addStretch()
        tree_layout.addLayout(tree_buttons)
        
        main_layout.addLayout(tree_layout, 1)
        
        form_layout = QVBoxLayout()
        form_label = QLabel("✏️ Редактирование:")
        form_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #475569;")
        form_layout.addWidget(form_label)
        
        form_group = QFormLayout()
        form_group.setSpacing(15)
        form_group.setLabelAlignment(Qt.AlignRight)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Введите название категории")
        self.name_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_group.addRow("🏷️ Название:", self.name_input)
        
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Введите описание категории")
        self.description_input.setMaximumHeight(100)
        self.description_input.setStyleSheet("""
            QTextEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_group.addRow("📝 Описание:", self.description_input)
        
        self.parent_combo = QComboBox()
        self.parent_combo.addItem("(Без родителя)", None)
        self.parent_combo.setPlaceholderText("Родительская категория")
        self.parent_combo.setStyleSheet("""
            QComboBox {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 6px;
            }
        """)
        form_group.addRow("📂 Родительская:", self.parent_combo)
        
        form_layout.addLayout(form_group)
        
        form_buttons = QHBoxLayout()
        form_buttons.addStretch()
        self.cancel_btn = QPushButton("❌ Отмена")
        self.cancel_btn.clicked.connect(self.cancel_edit)
        self.cancel_btn.setStyleSheet("""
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
        form_buttons.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("✅ Сохранить")
        self.save_btn.clicked.connect(self.save_category)
        self.save_btn.setStyleSheet("""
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
        form_buttons.addWidget(self.save_btn)
        
        form_layout.addLayout(form_buttons)
        form_layout.addStretch()
        
        main_layout.addLayout(form_layout, 1)
        
        layout.addLayout(main_layout)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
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
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_categories(self):
        self.categories_tree.clear()
        categories = self.db.get_categories_tree()
        self.load_parent_combo()
        
        category_map = {}
        root_items = []
        
        for cat in categories:
            item = QTreeWidgetItem([
                cat['name'],
                str(cat.get('product_count', 0)),
                cat.get('description', '') or ''
            ])
            item.setData(0, Qt.UserRole, cat['id'])
            category_map[cat['id']] = item
            
            if cat.get('parent_id') is None:
                root_items.append(item)
            else:
                parent_item = category_map.get(cat['parent_id'])
                if parent_item:
                    parent_item.addChild(item)
        
        for item in root_items:
            self.categories_tree.addTopLevelItem(item)
        
        self.categories_tree.expandAll()
    
    def load_parent_combo(self, exclude_id=None):
        self.parent_combo.clear()
        self.parent_combo.addItem("(Без родителя)", None)
        
        def is_ancestor(candidate_id, target_id):
            if candidate_id == target_id:
                return True
            category = self.db.get_category(target_id)
            if category and category.get('parent_id'):
                if category['parent_id'] == candidate_id:
                    return True
                return is_ancestor(candidate_id, category['parent_id'])
            return False
        
        categories = self.db.get_categories_tree()
        for cat in categories:
            if exclude_id:
                if cat['id'] == exclude_id:
                    continue
                if is_ancestor(cat['id'], exclude_id):
                    continue
            
            if cat.get('parent_id') is None:
                display_name = cat['name']
                self.parent_combo.addItem(display_name, cat['id'])
            else:
                path = self.db.get_category_path(cat['id'])
                display_name = " > ".join([c['name'] for c in path])
                self.parent_combo.addItem(display_name, cat['id'])
    
    def on_category_selected(self, item, column):
        category_id = item.data(0, Qt.UserRole)
        if category_id:
            self.selected_category_id = category_id
            category = self.db.get_category(category_id)
            if category:
                self.name_input.setText(category['name'])
                self.description_input.setPlainText(category.get('description', '') or '')
                
                self.load_parent_combo(exclude_id=category_id)
                parent_id = category.get('parent_id')
                if parent_id:
                    index = self.parent_combo.findData(parent_id)
                    if index >= 0:
                        self.parent_combo.setCurrentIndex(index)
                    else:
                        self.parent_combo.setCurrentIndex(0)
                else:
                    self.parent_combo.setCurrentIndex(0)
    
    def add_category(self):
        self.selected_category_id = None
        self.name_input.clear()
        self.description_input.clear()
        self.load_parent_combo()
        self.parent_combo.setCurrentIndex(0)
        self.name_input.setFocus()
    
    def edit_category(self):
        if not self.selected_category_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите категорию для редактирования")
            return
    
    def delete_category(self):
        if not self.selected_category_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите категорию для удаления")
            return
        
        category = self.db.get_category(self.selected_category_id)
        if not category:
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы уверены, что хотите удалить категорию '{category['name']}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_category(self.selected_category_id, force=False)
                QMessageBox.information(self, "Успех", "Категория удалена")
                self.selected_category_id = None
                self.name_input.clear()
                self.description_input.clear()
                self.load_categories()
            except ValueError as e:
                reply = QMessageBox.question(
                    self,
                    "Предупреждение",
                    f"{str(e)}\n\nУдалить принудительно? (Товары и подкатегории будут отвязаны)",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.Yes:
                    try:
                        self.db.delete_category(self.selected_category_id, force=True)
                        QMessageBox.information(self, "Успех", "Категория удалена")
                        self.selected_category_id = None
                        self.name_input.clear()
                        self.description_input.clear()
                        self.load_categories()
                    except Exception as e:
                        QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении: {str(e)}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении: {str(e)}")
    
    def save_category(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название категории")
            return
        
        description = self.description_input.toPlainText().strip()
        parent_id = self.parent_combo.currentData()
        
        if self.selected_category_id:
            try:
                self.db.update_category(
                    self.selected_category_id,
                    name,
                    description,
                    parent_id
                )
                QMessageBox.information(self, "Успех", "Категория обновлена")
                self.load_categories()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при обновлении: {str(e)}")
        else:
            try:
                existing = self.db.get_category_by_name(name)
                if existing:
                    QMessageBox.warning(self, "Ошибка", "Категория с таким названием уже существует")
                    return
                
                self.db.add_category(name, description, parent_id)
                QMessageBox.information(self, "Успех", "Категория добавлена")
                self.load_categories()
                self.selected_category_id = None
                self.name_input.clear()
                self.description_input.clear()
                self.parent_combo.setCurrentIndex(0)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении: {str(e)}")
    
    def cancel_edit(self):
        self.selected_category_id = None
        self.name_input.clear()
        self.description_input.clear()
        self.load_parent_combo()
        self.parent_combo.setCurrentIndex(0)

