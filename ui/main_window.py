from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QTableWidget, QTableWidgetItem, QPushButton,
                             QLabel, QLineEdit, QMessageBox, QHeaderView,
                             QMenuBar, QMenu, QAction, QGroupBox, QDialog,
                             QComboBox, QDoubleSpinBox, QSpinBox, QCheckBox,
                             QDateEdit)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QKeySequence
from datetime import datetime, timedelta
from core.database import Database
from core.backup import BackupManager
from core.export import ExportManager
from core.statistics import StatisticsManager
from ui.product_dialog import ProductDialog
from ui.purchase_history import PurchaseHistoryWindow
from ui.product_suggestions import ProductSuggestionsWindow
from ui.backup_dialog import BackupDialog
from ui.export_dialog import ExportDialog
from ui.statistics_window import StatisticsWindow
from ui.product_history_dialog import ProductHistoryDialog
from ui.bulk_edit_dialog import BulkEditDialog
from ui.import_dialog import ImportDialog
from ui.trash_dialog import TrashDialog
from ui.settings_dialog import SettingsDialog
from ui.print_dialog import PrintDialog
from ui.theme_manager import ThemeManager
from ui.category_dialog import CategoryDialog
from ui.supplier_dialog import SupplierDialog
from ui.price_history_dialog import PriceHistoryDialog
from core.import_manager import ImportManager
from core.config import ConfigManager
from core.print_manager import PrintManager


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.config_manager = ConfigManager()
        self.backup_manager = BackupManager(config_manager=self.config_manager)
        include_deleted = self.config_manager.get('export.include_deleted', False)
        self.export_manager = ExportManager(self.db, include_deleted=include_deleted)
        self.import_manager = ImportManager(self.db)
        self.statistics_manager = StatisticsManager(self.db)
        self.print_manager = PrintManager(self.db)
        self.theme_manager = ThemeManager()
        self.sort_by = "name"
        self.sort_order = "ASC"

        self.current_page = 1
        self.items_per_page = 50
        self.total_items = 0

        self.shortcuts_config = self.load_shortcuts_config()
        theme = self.config_manager.get('theme.current', 'light')
        self.theme_manager.apply_theme(theme)
        self.init_ui()
        self.load_products()
        self.check_low_stock()
        self.setup_shortcuts()
        self.setup_context_menu()
        # Обновляем стили после инициализации UI
        self.update_theme_styles()

        if self.config_manager.get('auto_backup.enabled', False):
            self.backup_manager.start_auto_backup()
    
    def init_ui(self):
        self.setWindowTitle("Мойдодыр - Управление товарами")
        self.setGeometry(100, 100, 1400, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        # Фон центрального виджета будет установлен через тему
        central_widget.setStyleSheet("")
        
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        self.create_menu()
        self.create_toolbar()
        
        title_layout = QHBoxLayout()
        title = QLabel("Управление товарами")
        # Цвет заголовка будет установлен через тему
        title.setStyleSheet("""
            font-size: 24px; 
            font-weight: 700; 
            padding: 15px 0;
            letter-spacing: -0.5px;
        """)
        title_layout.addWidget(title)
        title_layout.addStretch()
        
        self.status_label = QLabel("Готов")
        self.status_label.setStyleSheet("""
            padding: 8px 16px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #10b981, stop:1 #059669);
            color: #000000;
            border-radius: 20px;
            font-weight: 600;
            font-size: 11px;
            min-width: 80px;
            text-align: center;
        """)
        title_layout.addWidget(self.status_label)
        
        main_layout.addLayout(title_layout)
        
        filter_group = QGroupBox("🔍 Фильтры и сортировка")
        # Стили QGroupBox будут применены через тему
        filter_group.setStyleSheet("")
        filter_layout = QVBoxLayout()
        
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Поиск по названию, описанию или категории...")
        self.search_input.textChanged.connect(self.apply_filters)
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                font-size: 12px;
                border-radius: 8px;
                border: 2px solid #e2e8f0;
            }
            QLineEdit:focus {
                border: 2px solid #6366f1;
                background-color: #fafafa;
            }
            QLineEdit:hover {
                border: 2px solid #cbd5e1;
            }
        """)
        search_layout.addWidget(QLabel("🔍 Поиск:"))
        search_layout.addWidget(self.search_input)
        

        self.regex_checkbox = QCheckBox("Регулярные выражения")
        self.regex_checkbox.setToolTip("Использовать регулярные выражения в поиске (например: ^товар.*)")
        self.regex_checkbox.stateChanged.connect(self.apply_filters)
        search_layout.addWidget(self.regex_checkbox)
        

        save_search_btn = QPushButton("Сохранить поиск")
        save_search_btn.setToolTip("Сохранить текущие фильтры как поисковый запрос")
        save_search_btn.clicked.connect(self.save_current_search)
        search_layout.addWidget(save_search_btn)
        
        load_search_btn = QPushButton("Загрузить поиск")
        load_search_btn.setToolTip("Загрузить сохраненный поисковый запрос")
        load_search_btn.clicked.connect(self.load_saved_search)
        search_layout.addWidget(load_search_btn)
        
        filter_layout.addLayout(search_layout)
        
        filters_row = QHBoxLayout()
        
        self.category_combo = QComboBox()
        self.category_combo.addItem("Все категории", None)
        self.category_combo.currentIndexChanged.connect(self.apply_filters)
        filters_row.addWidget(QLabel("Категория:"))
        filters_row.addWidget(self.category_combo)
        
        self.price_min_input = QDoubleSpinBox()
        self.price_min_input.setMinimum(0)
        self.price_min_input.setMaximum(999999.99)
        self.price_min_input.setPrefix("от ")
        self.price_min_input.setSuffix(" руб.")
        self.price_min_input.valueChanged.connect(self.apply_filters)
        filters_row.addWidget(QLabel("Цена:"))
        filters_row.addWidget(self.price_min_input)
        
        self.price_max_input = QDoubleSpinBox()
        self.price_max_input.setMinimum(0)
        self.price_max_input.setMaximum(999999.99)
        self.price_max_input.setValue(999999.99)
        self.price_max_input.setPrefix("до ")
        self.price_max_input.setSuffix(" руб.")
        self.price_max_input.valueChanged.connect(self.apply_filters)
        filters_row.addWidget(self.price_max_input)
        
        self.quantity_min_input = QSpinBox()
        self.quantity_min_input.setMinimum(0)
        self.quantity_min_input.setMaximum(999999)
        self.quantity_min_input.valueChanged.connect(self.apply_filters)
        filters_row.addWidget(QLabel("Количество от:"))
        filters_row.addWidget(self.quantity_min_input)
        
        clear_filters_btn = QPushButton("🔄 Сбросить")
        clear_filters_btn.clicked.connect(self.clear_filters)
        clear_filters_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #475569;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
            }
        """)
        filters_row.addWidget(clear_filters_btn)
        
        filters_row.addStretch()
        filter_layout.addLayout(filters_row)
        

        date_filter_layout = QHBoxLayout()
        self.date_from_input = QDateEdit()
        self.date_from_input.setDate(QDate.currentDate().addYears(-1))
        self.date_from_input.setCalendarPopup(True)
        self.date_from_input.dateChanged.connect(self.apply_filters)
        self.date_from_checkbox = QCheckBox("Дата от:")
        self.date_from_checkbox.stateChanged.connect(self.apply_filters)
        date_filter_layout.addWidget(self.date_from_checkbox)
        date_filter_layout.addWidget(self.date_from_input)
        
        self.date_to_input = QDateEdit()
        self.date_to_input.setDate(QDate.currentDate())
        self.date_to_input.setCalendarPopup(True)
        self.date_to_input.dateChanged.connect(self.apply_filters)
        self.date_to_checkbox = QCheckBox("Дата до:")
        self.date_to_checkbox.stateChanged.connect(self.apply_filters)
        date_filter_layout.addWidget(self.date_to_checkbox)
        date_filter_layout.addWidget(self.date_to_input)
        
        date_filter_layout.addStretch()
        filter_layout.addLayout(date_filter_layout)
        
        sort_layout = QHBoxLayout()
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Название", "Цена", "Количество", "Категория", "Дата добавления"])
        self.sort_combo.currentIndexChanged.connect(self.change_sort)
        sort_layout.addWidget(QLabel("Сортировка:"))
        sort_layout.addWidget(self.sort_combo)
        
        self.sort_order_btn = QPushButton("↑ Возрастание")
        self.sort_order_btn.clicked.connect(self.toggle_sort_order)
        sort_layout.addWidget(self.sort_order_btn)
        
        sort_layout.addStretch()
        filter_layout.addLayout(sort_layout)
        
        filter_group.setLayout(filter_layout)
        main_layout.addWidget(filter_group)
        
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(7)
        self.products_table.setHorizontalHeaderLabels([
            "🆔 ID", "📦 Название", "📝 Описание", "💰 Цена", "📊 Количество", "🏷️ Категория", "📊 Штрих-код"
        ])
        self.products_table.horizontalHeader().setStretchLastSection(True)
        self.products_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.products_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.products_table.setSelectionMode(QTableWidget.ExtendedSelection)
        self.products_table.itemDoubleClicked.connect(self.edit_product)
        self.products_table.setSortingEnabled(False)
        self.products_table.setAlternatingRowColors(True)
        self.products_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.products_table.customContextMenuRequested.connect(self.show_context_menu)
        self.products_table.setShowGrid(False)
        self.products_table.verticalHeader().setVisible(False)
        # Стили таблицы будут применены через тему
        self.products_table.setStyleSheet("")
        main_layout.addWidget(self.products_table)
        

        pagination_layout = QHBoxLayout()
        self.pagination_label = QLabel("📄 Страница 1 из 1 (0 товаров)")
        self.pagination_label.setStyleSheet("""
            QLabel {
                color: #64748b;
                font-weight: 600;
                font-size: 12px;
                padding: 8px;
            }
        """)
        pagination_layout.addWidget(self.pagination_label)
        
        self.prev_page_btn = QPushButton("◀️ Предыдущая")
        self.prev_page_btn.clicked.connect(self.prev_page)
        self.prev_page_btn.setEnabled(False)
        self.prev_page_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #475569;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover:enabled {
                background-color: #e2e8f0;
            }
            QPushButton:disabled {
                color: #cbd5e1;
            }
        """)
        pagination_layout.addWidget(self.prev_page_btn)
        
        self.items_per_page_combo = QComboBox()
        self.items_per_page_combo.addItems(["25", "50", "100", "200", "Все"])
        self.items_per_page_combo.setCurrentText("50")
        self.items_per_page_combo.currentTextChanged.connect(self.change_items_per_page)
        self.items_per_page_combo.setStyleSheet("""
            QComboBox {
                padding: 8px 12px;
                border-radius: 6px;
            }
        """)
        pagination_layout.addWidget(QLabel("📊 На странице:"))
        pagination_layout.addWidget(self.items_per_page_combo)
        
        self.next_page_btn = QPushButton("Следующая ▶️")
        self.next_page_btn.clicked.connect(self.next_page)
        self.next_page_btn.setEnabled(False)
        self.next_page_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #475569;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: 600;
                font-size: 11px;
            }
            QPushButton:hover:enabled {
                background-color: #e2e8f0;
            }
            QPushButton:disabled {
                color: #cbd5e1;
            }
        """)
        pagination_layout.addWidget(self.next_page_btn)
        
        pagination_layout.addStretch()
        main_layout.addLayout(pagination_layout)
        
        buttons_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("➕ Добавить товар")
        self.add_btn.clicked.connect(self.add_product)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #10b981, stop:1 #059669);
                color: #000000;
                font-weight: 600;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34d399, stop:1 #10b981);
                color: #000000;
            }
        """)
        buttons_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("✏️ Редактировать")
        self.edit_btn.clicked.connect(self.edit_product)
        buttons_layout.addWidget(self.edit_btn)
        
        self.history_btn = QPushButton("📜 История")
        self.history_btn.clicked.connect(self.show_product_history)
        buttons_layout.addWidget(self.history_btn)
        
        self.price_history_btn = QPushButton("📈 История цен")
        self.price_history_btn.clicked.connect(self.show_price_history)
        buttons_layout.addWidget(self.price_history_btn)
        
        self.bulk_edit_btn = QPushButton("📝 Массовое редактирование")
        self.bulk_edit_btn.clicked.connect(self.bulk_edit)
        buttons_layout.addWidget(self.bulk_edit_btn)
        
        self.delete_btn = QPushButton("🗑️ Удалить")
        self.delete_btn.clicked.connect(self.delete_product)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: #000000;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f87171, stop:1 #ef4444);
                color: #000000;
            }
        """)
        buttons_layout.addWidget(self.delete_btn)
        
        self.suggestions_btn = QPushButton("💡 Предложения")
        self.suggestions_btn.clicked.connect(self.open_suggestions)
        buttons_layout.addWidget(self.suggestions_btn)
        
        self.low_stock_btn = QPushButton("⚠️ Низкие остатки")
        self.low_stock_btn.clicked.connect(self.show_low_stock)
        self.low_stock_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f59e0b, stop:1 #d97706);
                color: #000000;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #fbbf24, stop:1 #f59e0b);
                color: #000000;
            }
        """)
        buttons_layout.addWidget(self.low_stock_btn)
        
        self.refresh_btn = QPushButton("🔄 Обновить")
        self.refresh_btn.clicked.connect(self.load_products)
        buttons_layout.addWidget(self.refresh_btn)
        
        buttons_layout.addStretch()
        
        main_layout.addLayout(buttons_layout)
    
    def create_toolbar(self):
        toolbar = self.addToolBar("Основные")
        toolbar.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        
        add_action = QAction("Добавить", self)
        add_action.setShortcut("Ctrl+N")
        add_action.triggered.connect(self.add_product)
        toolbar.addAction(add_action)
        
        edit_action = QAction("Редактировать", self)
        edit_action.setShortcut("Ctrl+E")
        edit_action.triggered.connect(self.edit_product)
        toolbar.addAction(edit_action)
        
        toolbar.addSeparator()
        
        refresh_action = QAction("Обновить", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.load_products)
        toolbar.addAction(refresh_action)
        
        toolbar.addSeparator()
        
        stats_action = QAction("Статистика", self)
        stats_action.triggered.connect(self.open_statistics)
        toolbar.addAction(stats_action)
        
        print_action = QAction("Печать", self)
        print_action.triggered.connect(self.open_print)
        toolbar.addAction(print_action)
    
    def create_menu(self):
        menubar = self.menuBar()
        
        products_menu = menubar.addMenu("Товары")
        add_action = QAction("Добавить товар", self)
        add_action.triggered.connect(self.add_product)
        products_menu.addAction(add_action)
        
        products_menu.addSeparator()
        
        categories_action = QAction("Управление категориями", self)
        categories_action.triggered.connect(self.open_categories)
        products_menu.addAction(categories_action)
        
        suppliers_action = QAction("Управление поставщиками", self)
        suppliers_action.triggered.connect(self.open_suppliers)
        products_menu.addAction(suppliers_action)
        
        products_menu.addSeparator()
        
        low_stock_action = QAction("Товары с низкими остатками", self)
        low_stock_action.triggered.connect(self.show_low_stock)
        products_menu.addAction(low_stock_action)
        
        price_history_action = QAction("История цен", self)
        price_history_action.triggered.connect(self.show_price_history)
        products_menu.addAction(price_history_action)
        
        history_menu = menubar.addMenu("История")
        history_action = QAction("История покупок", self)
        history_action.triggered.connect(self.open_purchase_history)
        history_menu.addAction(history_action)
        
        reports_menu = menubar.addMenu("Отчеты")
        statistics_action = QAction("Статистика и отчеты", self)
        statistics_action.triggered.connect(self.open_statistics)
        reports_menu.addAction(statistics_action)
        
        suggestions_menu = menubar.addMenu("Предложения")
        suggestions_action = QAction("Управление предложениями", self)
        suggestions_action.triggered.connect(self.open_suggestions)
        suggestions_menu.addAction(suggestions_action)
        
        settings_menu = menubar.addMenu("Настройки")
        backup_action = QAction("Резервное копирование", self)
        backup_action.triggered.connect(self.open_backup)
        settings_menu.addAction(backup_action)
        
        export_action = QAction("Экспорт данных", self)
        export_action.triggered.connect(self.open_export)
        settings_menu.addAction(export_action)
        
        import_action = QAction("Импорт данных", self)
        import_action.triggered.connect(self.open_import)
        settings_menu.addAction(import_action)
        
        settings_action = QAction("Настройки", self)
        settings_action.triggered.connect(self.open_settings)
        settings_menu.addAction(settings_action)
        
        theme_action = QAction("Темная тема", self)
        theme_action.triggered.connect(self.toggle_theme)
        settings_menu.addAction(theme_action)
        
        trash_action = QAction("Корзина", self)
        trash_action.triggered.connect(self.open_trash)
        settings_menu.addAction(trash_action)
        
        help_menu = menubar.addMenu("Справка")
        print_action = QAction("Печать отчетов", self)
        print_action.triggered.connect(self.open_print)
        help_menu.addAction(print_action)
        
        shortcuts_action = QAction("Горячие клавиши", self)
        shortcuts_action.triggered.connect(self.show_shortcuts_help)
        help_menu.addAction(shortcuts_action)
        
        help_menu.addSeparator()
        
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def update_categories(self):
        categories = self.db.get_categories_tree()
        current_category_id = self.category_combo.currentData()
        self.category_combo.clear()
        self.category_combo.addItem("Все категории", None)
        
        for cat in categories:
            if cat.get('parent_id') is None:
                display_name = cat['name']
                self.category_combo.addItem(display_name, cat['id'])
            else:
                path = self.db.get_category_path(cat['id'])
                display_name = " > ".join([c['name'] for c in path])
                self.category_combo.addItem(display_name, cat['id'])
        
        if current_category_id:
            index = self.category_combo.findData(current_category_id)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
    
    def load_products(self):
        self.status_label.setText("Загрузка...")
        self.status_label.setStyleSheet("""
            padding: 8px 16px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #3b82f6, stop:1 #2563eb);
            color: white;
            border-radius: 20px;
            font-weight: 600;
            font-size: 11px;
            min-width: 80px;
            text-align: center;
        """)
        try:
            self.update_categories()
            self.apply_filters()
            self.check_low_stock()
            products_count = self.products_table.rowCount()
            self.status_label.setText(f"✓ {products_count} товаров")
            self.status_label.setStyleSheet("""
                padding: 8px 16px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                border-radius: 20px;
                font-weight: 600;
                font-size: 11px;
                min-width: 80px;
                text-align: center;
            """)
        except Exception as e:
            self.status_label.setText(f"✗ Ошибка")
            self.status_label.setStyleSheet("""
                padding: 8px 16px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                border-radius: 20px;
                font-weight: 600;
                font-size: 11px;
                min-width: 80px;
                text-align: center;
            """)
    
    def apply_filters(self, reset_page=True):
        if reset_page:
            self.current_page = 1
        
        category_data = self.category_combo.currentData()
        category = None
        category_id = None
        
        if category_data:
            if isinstance(category_data, int):
                category_id = category_data
            else:
                category = category_data
        
        price_min = self.price_min_input.value() if self.price_min_input.value() > 0 else None
        price_max = self.price_max_input.value() if self.price_max_input.value() < 999999.99 else None
        quantity_min = self.quantity_min_input.value() if self.quantity_min_input.value() > 0 else None
        search_text = self.search_input.text().strip() if self.search_input.text().strip() else None
        use_regex = self.regex_checkbox.isChecked()
        

        date_from = None
        if self.date_from_checkbox.isChecked():
            date_from = self.date_from_input.date().toString("yyyy-MM-dd")
        
        date_to = None
        if self.date_to_checkbox.isChecked():
            date_to = self.date_to_input.date().toString("yyyy-MM-dd")
        
        sort_map = {
            0: "name",
            1: "price",
            2: "quantity",
            3: "category",
            4: "created_at"
        }
        sort_by = sort_map.get(self.sort_combo.currentIndex(), "name")
        

        limit = None
        offset = None
        if self.items_per_page_combo.currentText() != "Все":
            limit = int(self.items_per_page_combo.currentText())
            offset = (self.current_page - 1) * limit
        
        products, total_count = self.db.get_products_paginated(
            category=category,
            category_id=category_id,
            price_min=price_min,
            price_max=price_max,
            quantity_min=quantity_min,
            search_text=search_text,
            sort_by=sort_by,
            order=self.sort_order,
            date_from=date_from,
            date_to=date_to,
            use_regex=use_regex,
            limit=limit,
            offset=offset
        )
        
        self.total_items = total_count
        self.products_table.setRowCount(len(products))
        
        from PyQt5.QtGui import QColor, QBrush, QFont
        
        for row, product in enumerate(products):
            id_item = QTableWidgetItem(str(product['id']))
            id_item.setFont(QFont("Segoe UI", 9, QFont.Bold))
            id_item.setForeground(QBrush(QColor("#64748b")))
            self.products_table.setItem(row, 0, id_item)
            
            name_item = QTableWidgetItem(product['name'])
            name_item.setFont(QFont("Segoe UI", 10, QFont.Medium))
            self.products_table.setItem(row, 1, name_item)
            
            desc_item = QTableWidgetItem(product['description'] or '—')
            desc_item.setForeground(QBrush(QColor("#64748b")))
            self.products_table.setItem(row, 2, desc_item)
            
            price = product['price']
            price_item = QTableWidgetItem(f"{price:,.2f} ₽".replace(',', ' '))
            price_item.setFont(QFont("Segoe UI", 10, QFont.SemiBold))
            price_item.setForeground(QBrush(QColor("#059669")))
            price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.products_table.setItem(row, 3, price_item)
            
            quantity = product['quantity']
            min_quantity = product.get('min_quantity', 0)
            quantity_item = QTableWidgetItem(str(quantity))
            quantity_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            
            if min_quantity > 0 and quantity <= min_quantity:
                quantity_item.setForeground(QBrush(QColor("#dc2626")))
                quantity_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
                quantity_item.setBackground(QBrush(QColor("#fee2e2")))
            elif quantity == 0:
                quantity_item.setForeground(QBrush(QColor("#f59e0b")))
                quantity_item.setFont(QFont("Segoe UI", 10, QFont.Medium))
            else:
                quantity_item.setForeground(QBrush(QColor("#059669")))
                quantity_item.setFont(QFont("Segoe UI", 10, QFont.Medium))
            
            self.products_table.setItem(row, 4, quantity_item)
            
            category_item = QTableWidgetItem(product['category'] or '—')
            category_item.setForeground(QBrush(QColor("#6366f1")))
            category_item.setFont(QFont("Segoe UI", 9))
            self.products_table.setItem(row, 5, category_item)
            
            barcode = product.get('barcode', '') or '—'
            barcode_item = QTableWidgetItem(barcode)
            barcode_item.setForeground(QBrush(QColor("#64748b")))
            barcode_item.setFont(QFont("Segoe UI", 9, QFont.Monospace))
            barcode_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.products_table.setItem(row, 6, barcode_item)
        
        self.products_table.resizeColumnsToContents()
        self.products_table.setColumnWidth(2, 200)
        self.update_pagination()
    
    def clear_filters(self):
        self.search_input.clear()
        self.category_combo.setCurrentIndex(0)
        self.price_min_input.setValue(0)
        self.price_max_input.setValue(999999.99)
        self.quantity_min_input.setValue(0)
        self.regex_checkbox.setChecked(False)
        self.date_from_checkbox.setChecked(False)
        self.date_to_checkbox.setChecked(False)
        self.current_page = 1
        self.apply_filters(reset_page=True)
    
    def update_pagination(self):
        """Обновление элементов пагинации"""
        if self.items_per_page_combo.currentText() == "Все":
            total_pages = 1
            self.prev_page_btn.setEnabled(False)
            self.next_page_btn.setEnabled(False)
            self.pagination_label.setText(f"📊 Всего товаров: {self.total_items}")
        else:
            items_per_page = int(self.items_per_page_combo.currentText())
            total_pages = (self.total_items + items_per_page - 1) // items_per_page if self.total_items > 0 else 1
            self.prev_page_btn.setEnabled(self.current_page > 1)
            self.next_page_btn.setEnabled(self.current_page < total_pages)
            start_item = (self.current_page - 1) * items_per_page + 1
            end_item = min(self.current_page * items_per_page, self.total_items)
            self.pagination_label.setText(
                f"📄 Страница {self.current_page} из {total_pages} "
                f"({start_item}-{end_item} из {self.total_items} товаров)"
            )
    
    def prev_page(self):
        """Переход на предыдущую страницу"""
        if self.current_page > 1:
            self.current_page -= 1
            self.apply_filters(reset_page=False)
    
    def next_page(self):
        """Переход на следующую страницу"""
        if self.items_per_page_combo.currentText() != "Все":
            items_per_page = int(self.items_per_page_combo.currentText())
            total_pages = (self.total_items + items_per_page - 1) // items_per_page if self.total_items > 0 else 1
            if self.current_page < total_pages:
                self.current_page += 1
                self.apply_filters(reset_page=False)
    
    def change_items_per_page(self):
        """Изменение количества элементов на странице"""
        self.current_page = 1
        if self.items_per_page_combo.currentText() == "Все":
            self.items_per_page = None
        else:
            self.items_per_page = int(self.items_per_page_combo.currentText())
        self.apply_filters(reset_page=True)
    
    def change_sort(self):
        self.apply_filters()
    
    def toggle_sort_order(self):
        if self.sort_order == "ASC":
            self.sort_order = "DESC"
            self.sort_order_btn.setText("⬇️ Убывание")
        else:
            self.sort_order = "ASC"
            self.sort_order_btn.setText("⬆️ Возрастание")
        self.apply_filters()
    
    def check_low_stock(self):
        if not self.config_manager.get('notifications.low_stock_enabled', True):
            return
        
        low_stock = self.db.get_low_stock_products()
        if low_stock:
            count = len(low_stock)
            self.low_stock_btn.setText(f"⚠️ Низкие остатки ({count})")
            self.low_stock_btn.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #f59e0b, stop:1 #d97706);
                    color: white;
                    font-weight: 700;
                    padding: 10px 20px;
                    animation: pulse 2s infinite;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #fbbf24, stop:1 #f59e0b);
                }
            """)
            
            if self.config_manager.get('notifications.show_popup', True):
                msg = f"Внимание! {count} товар(ов) с низкими остатками:\n\n"
                for product in low_stock[:5]:
                    msg += f"• {product['name']}: {product['quantity']} (мин: {product.get('min_quantity', 0)})\n"
                if count > 5:
                    msg += f"\n... и еще {count - 5} товаров"
                QMessageBox.warning(self, "Низкие остатки", msg)
        else:
            self.low_stock_btn.setText("⚠️ Низкие остатки")
            self.low_stock_btn.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #10b981, stop:1 #059669);
                    color: white;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #34d399, stop:1 #10b981);
                }
            """)
    
    def show_low_stock(self):
        low_stock = self.db.get_low_stock_products()
        if not low_stock:
            QMessageBox.information(self, "Информация", "Нет товаров с низкими остатками")
            return
        
        msg = "Товары с низкими остатками:\n\n"
        for product in low_stock:
            msg += f"{product['name']}: {product['quantity']} (мин: {product.get('min_quantity', 0)})\n"
        
        QMessageBox.warning(self, "Низкие остатки", msg)
        self.category_combo.setCurrentIndex(0)
        self.search_input.clear()
        self.price_min_input.setValue(0)
        self.price_max_input.setValue(999999.99)
        self.quantity_min_input.setValue(0)
        products = self.db.get_low_stock_products()
        self.products_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.products_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.products_table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.products_table.setItem(row, 2, QTableWidgetItem(product['description'] or ''))
            price_item = QTableWidgetItem(f"{product['price']:.2f} руб.")
            self.products_table.setItem(row, 3, price_item)
            quantity_item = QTableWidgetItem(str(product['quantity']))
            quantity_item.setForeground(Qt.red)
            self.products_table.setItem(row, 4, quantity_item)
            self.products_table.setItem(row, 5, QTableWidgetItem(product['category'] or ''))
        
        self.products_table.resizeColumnsToContents()
    
    def get_selected_product_id(self) -> int:
        current_row = self.products_table.currentRow()
        if current_row >= 0:
            item = self.products_table.item(current_row, 0)
            return int(item.text())
        return None
    
    def get_selected_product_ids(self) -> list:
        selected_ids = []
        for item in self.products_table.selectedItems():
            row = item.row()
            id_item = self.products_table.item(row, 0)
            if id_item:
                product_id = int(id_item.text())
                if product_id not in selected_ids:
                    selected_ids.append(product_id)
        return selected_ids
    
    def add_product(self):
        dialog = ProductDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
    
    def edit_product(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите товар для редактирования")
            return
        
        product = self.db.get_product(product_id)
        if not product:
            QMessageBox.warning(self, "Ошибка", "Товар не найден")
            return
        
        dialog = ProductDialog(self, product)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
    
    def show_product_history(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите товар для просмотра истории")
            return
        
        product = self.db.get_product(product_id)
        if not product:
            QMessageBox.warning(self, "Ошибка", "Товар не найден")
            return
        
        dialog = ProductHistoryDialog(self.db, product_id, product['name'], self)
        dialog.exec_()
    
    def bulk_edit(self):
        selected_ids = self.get_selected_product_ids()
        if not selected_ids:
            QMessageBox.warning(self, "Предупреждение", "Выберите товары для массового редактирования")
            return
        
        dialog = BulkEditDialog(self.db, selected_ids, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
            self.check_low_stock()
    
    def delete_product(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите товар для удаления")
            return
        
        product = self.db.get_product(product_id)
        if not product:
            QMessageBox.warning(self, "Ошибка", "Товар не найден")
            return
        
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Вы уверены, что хотите удалить товар '{product['name']}'?\nТовар будет перемещен в корзину и может быть восстановлен.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db.delete_product(product_id, soft_delete=True)
            self.load_products()
            QMessageBox.information(self, "Успех", "Товар перемещен в корзину")
    
    def open_purchase_history(self):
        self.history_window = PurchaseHistoryWindow(self.db, self)
        self.history_window.show()
    
    def open_suggestions(self):
        product_id = self.get_selected_product_id()
        self.suggestions_window = ProductSuggestionsWindow(self.db, self, product_id)
        self.suggestions_window.show()
    
    def open_backup(self):
        dialog = BackupDialog(self.backup_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self.db = Database()
            self.export_manager = ExportManager(self.db)
            self.load_products()
    
    def open_export(self):
        dialog = ExportDialog(self.export_manager, self)
        dialog.exec_()
    
    def open_statistics(self):
        self.statistics_window = StatisticsWindow(self.statistics_manager, self)
        self.statistics_window.show()
    
    def open_import(self):
        dialog = ImportDialog(self.import_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
            self.check_low_stock()
    
    def load_shortcuts_config(self):
        """Загрузка конфигурации горячих клавиш"""
        default_shortcuts = {
            "add_product": "Ctrl+N",
            "edit_product": "Ctrl+E",
            "delete_product": "Ctrl+D",
            "refresh": "F5",
            "search": "Ctrl+F",
            "bulk_edit": "Ctrl+B",
            "statistics": "Ctrl+S",
            "export": "Ctrl+X",
            "import": "Ctrl+I"
        }
        

        shortcuts = {}
        for key, default in default_shortcuts.items():
            shortcuts[key] = self.config_manager.get(f'shortcuts.{key}', default)
        
        return shortcuts
    
    def setup_shortcuts(self):
        """Настройка горячих клавиш"""
        from PyQt5.QtWidgets import QShortcut
        
        self.shortcuts = {}
        

        key = self.shortcuts_config.get("add_product", "Ctrl+N")
        self.shortcuts['add'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['add'].activated.connect(self.add_product)
        

        key = self.shortcuts_config.get("edit_product", "Ctrl+E")
        self.shortcuts['edit'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['edit'].activated.connect(self.edit_product)
        

        key = self.shortcuts_config.get("delete_product", "Ctrl+D")
        self.shortcuts['delete'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['delete'].activated.connect(self.delete_product)
        

        key = self.shortcuts_config.get("refresh", "F5")
        self.shortcuts['refresh'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['refresh'].activated.connect(self.load_products)
        

        key = self.shortcuts_config.get("search", "Ctrl+F")
        self.shortcuts['search'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['search'].activated.connect(lambda: self.search_input.setFocus())
        

        key = self.shortcuts_config.get("bulk_edit", "Ctrl+B")
        self.shortcuts['bulk_edit'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['bulk_edit'].activated.connect(self.bulk_edit)
        

        key = self.shortcuts_config.get("statistics", "Ctrl+S")
        self.shortcuts['statistics'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['statistics'].activated.connect(self.open_statistics)
        

        key = self.shortcuts_config.get("export", "Ctrl+X")
        self.shortcuts['export'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['export'].activated.connect(self.open_export)
        

        key = self.shortcuts_config.get("import", "Ctrl+I")
        self.shortcuts['import'] = QShortcut(QKeySequence(key), self)
        self.shortcuts['import'].activated.connect(self.open_import)
    
    def get_shortcuts_help(self):
        """Получение списка горячих клавиш для справки"""
        shortcuts_list = [
            ("Добавить товар", self.shortcuts_config.get("add_product", "Ctrl+N")),
            ("Редактировать товар", self.shortcuts_config.get("edit_product", "Ctrl+E")),
            ("Удалить товар", self.shortcuts_config.get("delete_product", "Ctrl+D")),
            ("Обновить", self.shortcuts_config.get("refresh", "F5")),
            ("Поиск", self.shortcuts_config.get("search", "Ctrl+F")),
            ("Массовое редактирование", self.shortcuts_config.get("bulk_edit", "Ctrl+B")),
            ("Статистика", self.shortcuts_config.get("statistics", "Ctrl+S")),
            ("Экспорт", self.shortcuts_config.get("export", "Ctrl+X")),
            ("Импорт", self.shortcuts_config.get("import", "Ctrl+I")),
        ]
        return shortcuts_list
    
    def setup_context_menu(self):
        self.context_menu = QMenu(self)
        
        edit_action = self.context_menu.addAction("Редактировать")
        edit_action.triggered.connect(self.edit_product)
        
        history_action = self.context_menu.addAction("История изменений")
        history_action.triggered.connect(self.show_product_history)
        
        self.context_menu.addSeparator()
        
        delete_action = self.context_menu.addAction("Удалить")
        delete_action.triggered.connect(self.delete_product)
        
        bulk_edit_action = self.context_menu.addAction("Массовое редактирование")
        bulk_edit_action.triggered.connect(self.bulk_edit)
        
        self.context_menu.addSeparator()
        
        suggestions_action = self.context_menu.addAction("Предложения товаров")
        suggestions_action.triggered.connect(self.open_suggestions)
        
        self.context_menu.addSeparator()
        
        price_history_action = self.context_menu.addAction("История цен")
        price_history_action.triggered.connect(self.show_price_history)
    
    def show_context_menu(self, position):
        if self.products_table.itemAt(position):
            self.context_menu.exec_(self.products_table.mapToGlobal(position))
    
    def open_settings(self):
        dialog = SettingsDialog(self.config_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self.products_table.setAlternatingRowColors(
                self.config_manager.get('table.alternate_row_colors', True)
            )
            if self.config_manager.get('notifications.low_stock_enabled', True):
                self.check_low_stock()
            theme = self.config_manager.get('theme.current', 'light')
            self.theme_manager.apply_theme(theme)
    
    def open_trash(self):
        dialog = TrashDialog(self.db, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
    
    def update_theme_styles(self):
        """Обновление стилей элементов после применения темы"""
        colors = self.theme_manager.colors
        
        # Обновляем заголовок - находим все QLabel и проверяем текст
        for widget in self.findChildren(QLabel):
            if widget.text() == "Управление товарами":
                widget.setStyleSheet(f"""
                    font-size: 24px; 
                    font-weight: 700; 
                    padding: 15px 0;
                    color: {colors['text_primary']};
                    letter-spacing: -0.5px;
                """)
                break
        
        # Обновляем центральный виджет
        central_widget = self.centralWidget()
        if central_widget:
            central_widget.setStyleSheet(f"""
                QWidget {{
                    background-color: {colors['background']};
                }}
            """)
    
    def toggle_theme(self):
        self.theme_manager.toggle_theme()
        # Обновляем стили после переключения темы
        self.update_theme_styles()
    
    def open_print(self):
        dialog = PrintDialog(self.print_manager, self.db, self)
        dialog.exec_()
    
    def open_categories(self):
        dialog = CategoryDialog(self.db, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
    
    def open_suppliers(self):
        dialog = SupplierDialog(self.db, self)
        dialog.exec_()
    
    def show_price_history(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, "Предупреждение", "Выберите товар для просмотра истории цен")
            return
        
        product = self.db.get_product(product_id)
        if not product:
            QMessageBox.warning(self, "Ошибка", "Товар не найден")
            return
        
        dialog = PriceHistoryDialog(self.db, product_id, product['name'], self)
        dialog.exec_()
    
    def show_shortcuts_help(self):
        """Отображение подсказок по горячим клавишам"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Горячие клавиши")
        dialog.setMinimumWidth(500)
        dialog.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        dialog.setLayout(layout)
        
        table = QTableWidget()
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(["Действие", "Горячая клавиша"])
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.horizontalHeader().setStretchLastSection(True)
        
        shortcuts_list = self.get_shortcuts_help()
        table.setRowCount(len(shortcuts_list))
        
        for row, (action, shortcut) in enumerate(shortcuts_list):
            table.setItem(row, 0, QTableWidgetItem(action))
            table.setItem(row, 1, QTableWidgetItem(shortcut))
        
        table.resizeColumnsToContents()
        layout.addWidget(table)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(dialog.close)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def save_current_search(self):
        """Сохранение текущего поискового запроса"""
        from PyQt5.QtWidgets import QInputDialog, QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton
        
        name, ok = QInputDialog.getText(self, "Сохранить поиск", "Введите название поискового запроса:")
        if not ok or not name.strip():
            return
        

        category_data = self.category_combo.currentData()
        category_id = None
        if category_data and isinstance(category_data, int):
            category_id = category_data
        
        price_min = self.price_min_input.value() if self.price_min_input.value() > 0 else None
        price_max = self.price_max_input.value() if self.price_max_input.value() < 999999.99 else None
        quantity_min = self.quantity_min_input.value() if self.quantity_min_input.value() > 0 else None
        search_text = self.search_input.text().strip() if self.search_input.text().strip() else None
        use_regex = self.regex_checkbox.isChecked()
        
        date_from = None
        if self.date_from_checkbox.isChecked():
            date_from = self.date_from_input.date().toString("yyyy-MM-dd")
        
        date_to = None
        if self.date_to_checkbox.isChecked():
            date_to = self.date_to_input.date().toString("yyyy-MM-dd")
        
        sort_map = {
            0: "name",
            1: "price",
            2: "quantity",
            3: "category",
            4: "created_at"
        }
        sort_by = sort_map.get(self.sort_combo.currentIndex(), "name")
        sort_order = self.sort_order
        
        try:
            search_id = self.db.save_search(
                name=name,
                search_text=search_text,
                category_id=category_id,
                price_min=price_min,
                price_max=price_max,
                quantity_min=quantity_min,
                date_from=date_from,
                date_to=date_to,
                use_regex=use_regex,
                sort_by=sort_by,
                sort_order=sort_order
            )
            QMessageBox.information(self, "Успех", f"Поисковый запрос '{name}' сохранен")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить поисковый запрос: {str(e)}")
    
    def load_saved_search(self):
        """Загрузка сохраненного поискового запроса"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QHeaderView
        
        saved_searches = self.db.get_saved_searches()
        if not saved_searches:
            QMessageBox.information(self, "Информация", "Нет сохраненных поисковых запросов")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Загрузить сохраненный поиск")
        dialog.setModal(True)
        dialog.setMinimumWidth(700)
        dialog.setMinimumHeight(400)
        
        layout = QVBoxLayout()
        dialog.setLayout(layout)
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Название", "Поиск", "Категория", "Использований", "Последнее использование"])
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.horizontalHeader().setStretchLastSection(True)
        table.setRowCount(len(saved_searches))
        
        for row, search in enumerate(saved_searches):
            table.setItem(row, 0, QTableWidgetItem(search.get('name', '')))
            table.setItem(row, 1, QTableWidgetItem(search.get('search_text', '') or ''))
            
            category_name = ''
            if search.get('category_id'):
                cat = self.db.get_category(search['category_id'])
                if cat:
                    category_name = cat['name']
            table.setItem(row, 2, QTableWidgetItem(category_name))
            
            table.setItem(row, 3, QTableWidgetItem(str(search.get('use_count', 0))))
            last_used = search.get('last_used', '')
            if last_used:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(last_used.replace('Z', '+00:00'))
                    last_used = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    pass
            table.setItem(row, 4, QTableWidgetItem(last_used))
        
        table.resizeColumnsToContents()
        layout.addWidget(table)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        load_btn = QPushButton("Загрузить")
        load_btn.clicked.connect(dialog.accept)
        buttons_layout.addWidget(load_btn)
        
        delete_btn = QPushButton("Удалить")
        delete_btn.clicked.connect(lambda: self.delete_selected_search(table, dialog, saved_searches))
        buttons_layout.addWidget(delete_btn)
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(dialog.reject)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)
        
        if dialog.exec_() == QDialog.Accepted:
            current_row = table.currentRow()
            if current_row >= 0:
                search = saved_searches[current_row]
                self.apply_saved_search(search)
                self.db.update_search_usage(search['id'])
    
    def delete_selected_search(self, table, dialog, saved_searches):
        """Удаление выбранного поискового запроса"""
        current_row = table.currentRow()
        if current_row < 0:
            QMessageBox.warning(dialog, "Предупреждение", "Выберите поисковый запрос для удаления")
            return
        
        search = saved_searches[current_row]
        reply = QMessageBox.question(
            dialog,
            "Подтверждение",
            f"Удалить поисковый запрос '{search.get('name', '')}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db.delete_saved_search(search['id'])
                saved_searches.pop(current_row)
                table.removeRow(current_row)
                QMessageBox.information(dialog, "Успех", "Поисковый запрос удален")
            except Exception as e:
                QMessageBox.warning(dialog, "Ошибка", f"Не удалось удалить поисковый запрос: {str(e)}")
    
    def apply_saved_search(self, search):
        """Применение сохраненного поискового запроса"""

        if search.get('search_text'):
            self.search_input.setText(search['search_text'])
        else:
            self.search_input.clear()
        
        self.regex_checkbox.setChecked(bool(search.get('use_regex', 0)))
        

        if search.get('category_id'):
            index = self.category_combo.findData(search['category_id'])
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
        else:
            self.category_combo.setCurrentIndex(0)
        

        if search.get('price_min') is not None:
            self.price_min_input.setValue(search['price_min'])
        else:
            self.price_min_input.setValue(0)
        
        if search.get('price_max') is not None:
            self.price_max_input.setValue(search['price_max'])
        else:
            self.price_max_input.setValue(999999.99)
        

        if search.get('quantity_min') is not None:
            self.quantity_min_input.setValue(search['quantity_min'])
        else:
            self.quantity_min_input.setValue(0)
        

        if search.get('date_from'):
            from PyQt5.QtCore import QDate
            date = QDate.fromString(search['date_from'], "yyyy-MM-dd")
            if date.isValid():
                self.date_from_input.setDate(date)
                self.date_from_checkbox.setChecked(True)
            else:
                self.date_from_checkbox.setChecked(False)
        else:
            self.date_from_checkbox.setChecked(False)
        
        if search.get('date_to'):
            from PyQt5.QtCore import QDate
            date = QDate.fromString(search['date_to'], "yyyy-MM-dd")
            if date.isValid():
                self.date_to_input.setDate(date)
                self.date_to_checkbox.setChecked(True)
            else:
                self.date_to_checkbox.setChecked(False)
        else:
            self.date_to_checkbox.setChecked(False)
        

        sort_map = {
            "name": 0,
            "price": 1,
            "quantity": 2,
            "category": 3,
            "created_at": 4
        }
        sort_by = search.get('sort_by', 'name')
        self.sort_combo.setCurrentIndex(sort_map.get(sort_by, 0))
        
        sort_order = search.get('sort_order', 'ASC')
        if sort_order == "DESC":
            self.sort_order = "DESC"
            self.sort_order_btn.setText("↓ Убывание")
        else:
            self.sort_order = "ASC"
            self.sort_order_btn.setText("↑ Возрастание")
        

        self.apply_filters()
    
    def show_about(self):
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            "О программе",
            """
            <h2>Система управления товарами "Мойдодыр"</h2>
            <p>Версия: 1.0</p>
            <p>Разработано для управления товарами компании "Мойдодыр"</p>
            <p><b>Функции:</b></p>
            <ul>
                <li>Управление товарами</li>
                <li>Управление категориями</li>
                <li>История покупок</li>
                <li>Предложения товаров</li>
                <li>Статистика и отчеты</li>
                <li>Резервное копирование</li>
                <li>Импорт/Экспорт данных</li>
            </ul>
            <p><b>Технологии:</b> Python 3, PyQt5, SQLite</p>
            """
        )
