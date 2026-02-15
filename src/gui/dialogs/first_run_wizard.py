"""
Мастер первого запуска.
Создание мастер-пароля и настройка базы данных.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from src.core.config import Config
from src.gui.widgets.password_entry import PasswordEntry


class FirstRunWizard(tk.Toplevel):
    """Окно мастера первого запуска."""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("First Run Setup")
        self.geometry("500x400")
        self.resizable(False, False)
        
        # Делаем модальным
        self.transient(parent)
        self.grab_set()
        
        self.config = Config()
        self.current_step = 0
        
        # Создаем шаги
        self.steps = [
            self._create_welcome_step,
            self._create_password_step,
            self._create_database_step,
            self._create_encryption_step,
            self._create_finish_step
        ]
        
        self._show_step(0)
    
    def _show_step(self, step_num):
        """Показать шаг с номером step_num."""
        # Очищаем окно
        for widget in self.winfo_children():
            widget.destroy()
        
        # Показываем текущий шаг
        self.steps[step_num]()
        self.current_step = step_num
    
    def _create_welcome_step(self):
        """Шаг 1: Приветствие."""
        ttk.Label(
            self,
            text="Welcome to CryptoSafe Manager!",
            font=('Arial', 16, 'bold')
        ).pack(pady=20)
        
        ttk.Label(
            self,
            text="This wizard will help you set up your password manager.\n\n"
                 "You will need to:\n"
                 "• Create a master password\n"
                 "• Choose database location\n"
                 "• Configure encryption settings",
            justify=tk.CENTER
        ).pack(pady=20)
        
        ttk.Button(
            self,
            text="Start Setup →",
            command=lambda: self._show_step(1)
        ).pack(pady=20)
    
    def _create_password_step(self):
        """Шаг 2: Создание мастер-пароля."""
        ttk.Label(
            self,
            text="Create Master Password",
            font=('Arial', 14, 'bold')
        ).pack(pady=20)
        
        # Поле для пароля
        frame = ttk.Frame(self)
        frame.pack(pady=10)
        
        ttk.Label(frame, text="Password:").grid(row=0, column=0, sticky='w', pady=5)
        self.password_entry = PasswordEntry(frame, show_password=False)
        self.password_entry.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(frame, text="Confirm:").grid(row=1, column=0, sticky='w', pady=5)
        self.confirm_entry = PasswordEntry(frame, show_password=False)
        self.confirm_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # Индикатор сложности (заглушка)
        ttk.Label(
            self,
            text="Password strength indicator (Sprint 2)"
        ).pack(pady=10)
        
        # Кнопки
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        
        ttk.Button(
            btn_frame,
            text="← Back",
            command=lambda: self._show_step(0)
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Next →",
            command=self._validate_password
        ).pack(side=tk.LEFT, padx=5)
    
    def _validate_password(self):
        """Проверка пароля."""
        pwd = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        if not pwd:
            messagebox.showerror("Error", "Password cannot be empty!")
            return
        
        if pwd != confirm:
            messagebox.showerror("Error", "Passwords do not match!")
            return
        
        if len(pwd) < 8:
            messagebox.showerror("Error", "Password must be at least 8 characters!")
            return
        
        # Сохраняем пароль (временно, будет заменено в Sprint 2)
        self.temp_password = pwd
        self._show_step(2)
    
    def _create_database_step(self):
        """Шаг 3: Выбор расположения базы данных."""
        ttk.Label(
            self,
            text="Database Location",
            font=('Arial', 14, 'bold')
        ).pack(pady=20)
        
        frame = ttk.Frame(self)
        frame.pack(pady=10)
        
        ttk.Label(frame, text="Path:").grid(row=0, column=0, sticky='w', pady=5)
        
        self.db_path_var = tk.StringVar(value=self.config.get_database_path())
        ttk.Entry(frame, textvariable=self.db_path_var, width=40).grid(row=0, column=1, padx=10)
        
        ttk.Button(
            frame,
            text="Browse...",
            command=self._browse_database_path
        ).grid(row=0, column=2)
        
        ttk.Label(
            self,
            text="All passwords will be stored in this file",
            foreground='gray'
        ).pack(pady=5)
        
        # Кнопки
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        
        ttk.Button(
            btn_frame,
            text="← Back",
            command=lambda: self._show_step(1)
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Next →",
            command=lambda: self._show_step(3)
        ).pack(side=tk.LEFT, padx=5)
    
    def _browse_database_path(self):
        """Выбор пути для базы данных."""
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            title="Select database file",
            defaultextension=".db",
            filetypes=[("SQLite DB", "*.db"), ("All files", "*.*")]
        )
        if filename:
            self.db_path_var.set(filename)
    
    def _create_encryption_step(self):
        """Шаг 4: Настройки шифрования."""
        ttk.Label(
            self,
            text="Encryption Settings",
            font=('Arial', 14, 'bold')
        ).pack(pady=20)
        
        ttk.Label(
            self,
            text="These settings will be used in Sprint 2",
            foreground='gray'
        ).pack(pady=5)
        
        frame = ttk.Frame(self)
        frame.pack(pady=10)
        
        # Алгоритм
        ttk.Label(frame, text="Algorithm:").grid(row=0, column=0, sticky='w', pady=5)
        self.algorithm_var = tk.StringVar(value="AES-256-GCM")
        ttk.Combobox(
            frame,
            textvariable=self.algorithm_var,
            values=["AES-256-GCM", "AES-256-CBC"],
            state='readonly'
        ).grid(row=0, column=1, padx=10)
        
        # KDF iterations (для Argon2)
        ttk.Label(frame, text="KDF iterations:").grid(row=1, column=0, sticky='w', pady=5)
        self.iterations_var = tk.StringVar(value="100000")
        ttk.Spinbox(frame, from_=10000, to=1000000, textvariable=self.iterations_var, width=10).grid(row=1, column=1, padx=10, sticky='w')
        
        ttk.Label(
            self,
            text="Higher iterations = more secure but slower",
            foreground='gray'
        ).pack()
        
        # Кнопки
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        
        ttk.Button(
            btn_frame,
            text="← Back",
            command=lambda: self._show_step(2)
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Finish",
            command=self._finish_setup
        ).pack(side=tk.LEFT, padx=5)
    
    def _create_finish_step(self):
        """Шаг 5: Завершение."""
        ttk.Label(
            self,
            text="Setup Complete!",
            font=('Arial', 16, 'bold')
        ).pack(pady=20)
        
        ttk.Label(
            self,
            text="Your password manager is ready to use.\n\n"
                 "Click Finish to start the application.",
            justify=tk.CENTER
        ).pack(pady=20)
        
        ttk.Button(
            self,
            text="Finish",
            command=self.destroy
        ).pack(pady=20)
    
    def _finish_setup(self):
        """Завершение настройки."""
        # Сохраняем настройки
        self.config.set_database_path(self.db_path_var.get())
        self.config.set("encryption.algorithm", self.algorithm_var.get())
        self.config.set("encryption.iterations", int(self.iterations_var.get()))
        
        # Здесь в Sprint 2 будет создание ключа из мастер-пароля
        print(f"Master password set (length: {len(self.temp_password)})")
        
        self._show_step(4)