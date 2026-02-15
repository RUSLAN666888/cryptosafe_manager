"""
Главное окно приложения.
Содержит меню, таблицу записей и статус бар.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from src.core.config import Config
from src.database.db import Database
from src.gui.widgets.secure_table import SecureTable
from src.core.state_manager import state_manager


class MainWindow:
    """Главное окно программы."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CryptoSafe Manager")
        self.root.geometry("900x600")
        
        # Настройки
        self.config = Config()
        
        # База данных (будет инициализирована после первого запуска)
        self.db = None
        
        # Состояние
        self.is_logged_in = False
        self.clipboard_timer = None

        from src.core.audit_logger import AuditLogger
        self.audit_logger = AuditLogger  # просто чтобы сохранить ссылку
        
        # Создаем интерфейс
        self._create_menu()
        self._create_toolbar()
        self._create_main_area()
        self._create_statusbar()
        
        # Проверяем первый запуск
        self._check_first_run()

                # Подключаем StateManager
        self.state = state_manager
        
        # Загружаем состояние из БД (если есть)
        if self.db:
            self.state.load_from_db(self.db)
        
        # Обновляем статусбар
        self._update_status_from_state()
    
    def _create_menu(self):
        """Создание меню (GUI-1)."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Database", command=self.new_database)
        file_menu.add_command(label="Open Database", command=self.open_database)
        file_menu.add_command(label="Backup", command=self.backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Add Entry", command=self.add_entry)
        edit_menu.add_command(label="Edit Entry", command=self.edit_entry)
        edit_menu.add_command(label="Delete Entry", command=self.delete_entry)
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Audit Logs", command=self.show_audit_logs)
        view_menu.add_command(label="Settings", command=self.show_settings)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def _create_toolbar(self):
        """Создание панели инструментов."""
        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        ttk.Button(toolbar, text="Add", command=self.add_entry).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Edit", command=self.edit_entry).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Delete", command=self.delete_entry).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=(10, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_entries())
        ttk.Entry(toolbar, textvariable=self.search_var, width=30).pack(side=tk.LEFT)
    
    def _create_main_area(self):
        """Создание основной области с таблицей."""
        # Фрейм для таблицы
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Создаем таблицу
        self.table = SecureTable(main_frame)
        self.table.pack(fill=tk.BOTH, expand=True)
        
        # Загружаем тестовые данные
        self._load_placeholder_data()
    
    def _create_statusbar(self):
        """Создание строки состояния (GUI-1)."""
        self.statusbar = ttk.Frame(self.root)
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Статус логина
        self.login_status = ttk.Label(self.statusbar, text="Not logged in")
        self.login_status.pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(self.statusbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Таймер буфера обмена (плейсхолдер)
        self.clipboard_status = ttk.Label(self.statusbar, text="Clipboard: --")
        self.clipboard_status.pack(side=tk.LEFT, padx=5)
        
        ttk.Separator(self.statusbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Версия
        ttk.Label(self.statusbar, text="v1.0 (Sprint 1)").pack(side=tk.RIGHT, padx=5)
    
    def _load_placeholder_data(self):
        """Загрузка тестовых данных (GUI-1)."""
        placeholder_data = [
            {"id": 1, "title": "GitHub", "username": "user1", "url": "github.com", "created_at": "2024-01-01"},
            {"id": 2, "title": "Google", "username": "user2", "url": "google.com", "created_at": "2024-01-02"},
            {"id": 3, "title": "Facebook", "username": "user3", "url": "facebook.com", "created_at": "2024-01-03"},
        ]
        self.table.set_data(placeholder_data)
    
    def _check_first_run(self):
        """Проверка первого запуска."""
        first_run = self.config.get("first_run", True)
        if first_run:
            self.root.after(100, self._show_first_run_wizard)
    
    def _show_first_run_wizard(self):
        """Показать мастер первого запуска."""
        from src.gui.dialogs.first_run_wizard import FirstRunWizard
        wizard = FirstRunWizard(self.root)
        self.root.wait_window(wizard)
        
        # Обновляем статус
        self.config.set("first_run", False)
        self.login_status.config(text="Logged in")
    
    # --- Методы-заглушки для команд меню ---
    def new_database(self):
        messagebox.showinfo("Info", "New Database - будет в Sprint 2")
    
    def open_database(self):
        messagebox.showinfo("Info", "Open Database - будет в Sprint 2")
    
    def backup_database(self):
        messagebox.showinfo("Info", "Backup - будет в Sprint 8")
    
    def add_entry(self):
        messagebox.showinfo("Info", "Add Entry - будет в Sprint 3")
    
    def edit_entry(self):
        messagebox.showinfo("Info", "Edit Entry - будет в Sprint 3")
    
    def delete_entry(self):
        messagebox.showinfo("Info", "Delete Entry - будет в Sprint 3")
    
    def search_entries(self):
        """Поиск по записям (заглушка)."""
        pass
    
    def show_audit_logs(self):
        messagebox.showinfo("Info", "Audit Logs - будет в Sprint 5")
    
    def show_settings(self):
        from src.gui.dialogs.settings_dialog import SettingsDialog
        SettingsDialog(self.root)
    
    def show_about(self):
        messagebox.showinfo(
            "About CryptoSafe Manager",
            "CryptoSafe Manager v1.0\n"
            "Password manager for educational purposes\n"
            "Sprint 1 - GUI Shell"
        )
    
    def _update_status_from_state(self):
        """Обновить статусбар из состояния."""
        if self.state.is_logged_in():
            self.login_status.config(
                text=f"Logged in as: {self.state.get_current_user()}"
            )
        else:
            self.login_status.config(text="Not logged in")
        
        # Обновляем таймер буфера
        remaining = self.state.get_clipboard_remaining()
        if remaining > 0:
            self.clipboard_status.config(
                text=f"Clipboard: {remaining}s left"
            )
        else:
            self.clipboard_status.config(text="Clipboard: --")
    
    def on_activity(self):
        """Вызывать при любом действии пользователя."""
        self.state.update_activity()