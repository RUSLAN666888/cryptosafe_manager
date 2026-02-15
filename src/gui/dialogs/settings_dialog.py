"""
Диалог настроек (заглушка для Sprint 1).
"""

import tkinter as tk
from tkinter import ttk, messagebox
from src.core.config import Config


class SettingsDialog(tk.Toplevel):
    """Окно настроек с вкладками."""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("Settings")
        self.geometry("500x400")
        self.resizable(False, False)
        
        # Делаем модальным
        self.transient(parent)
        self.grab_set()
        
        self.config = Config()
        
        # Создаем вкладки
        self._create_notebook()
        
        # Кнопки внизу
        self._create_buttons()
    
    def _create_notebook(self):
        """Создание вкладок."""
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Вкладка Security
        security_frame = ttk.Frame(notebook)
        notebook.add(security_frame, text="Security")
        self._create_security_tab(security_frame)
        
        # Вкладка Appearance
        appearance_frame = ttk.Frame(notebook)
        notebook.add(appearance_frame, text="Appearance")
        self._create_appearance_tab(appearance_frame)
        
        # Вкладка Advanced
        advanced_frame = ttk.Frame(notebook)
        notebook.add(advanced_frame, text="Advanced")
        self._create_advanced_tab(advanced_frame)
    
    def _create_security_tab(self, parent):
        """Вкладка безопасности."""
        ttk.Label(
            parent,
            text="Security Settings (Sprint 4-7)",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)
        
        frame = ttk.Frame(parent)
        frame.pack(pady=10, padx=20, anchor='w')
        
        # Clipboard timeout
        ttk.Label(frame, text="Clipboard timeout (seconds):").grid(row=0, column=0, sticky='w', pady=5)
        self.clipboard_var = tk.StringVar(value=str(self.config.get_clipboard_timeout()))
        ttk.Spinbox(frame, from_=5, to=300, textvariable=self.clipboard_var, width=10).grid(row=0, column=1, padx=10)
        
        # Auto-lock
        ttk.Label(frame, text="Auto-lock after (minutes):").grid(row=1, column=0, sticky='w', pady=5)
        self.autolock_var = tk.StringVar(value=str(self.config.get("security.auto_lock_minutes", 5)))
        ttk.Spinbox(frame, from_=1, to=60, textvariable=self.autolock_var, width=10).grid(row=1, column=1, padx=10)
        
        ttk.Label(
            parent,
            text="🔧 More security settings in Sprint 4",
            foreground='gray'
        ).pack(pady=10)
    
    def _create_appearance_tab(self, parent):
        """Вкладка внешнего вида."""
        ttk.Label(
            parent,
            text="Appearance Settings (Future)",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)
        
        frame = ttk.Frame(parent)
        frame.pack(pady=10, padx=20, anchor='w')
        
        # Theme
        ttk.Label(frame, text="Theme:").grid(row=0, column=0, sticky='w', pady=5)
        self.theme_var = tk.StringVar(value=self.config.get_theme())
        ttk.Combobox(
            frame,
            textvariable=self.theme_var,
            values=["default", "dark", "light"],
            state='readonly'
        ).grid(row=0, column=1, padx=10)
        
        # Language
        ttk.Label(frame, text="Language:").grid(row=1, column=0, sticky='w', pady=5)
        self.language_var = tk.StringVar(value=self.config.get_language())
        ttk.Combobox(
            frame,
            textvariable=self.language_var,
            values=["ru", "en"],
            state='readonly'
        ).grid(row=1, column=1, padx=10)
        
        ttk.Label(
            parent,
            text="🔧 Theme support in future sprints",
            foreground='gray'
        ).pack(pady=10)
    
    def _create_advanced_tab(self, parent):
        """Вкладка дополнительных настроек."""
        ttk.Label(
            parent,
            text="Advanced Settings (Sprint 6-8)",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)
        
        frame = ttk.Frame(parent)
        frame.pack(pady=10, padx=20, anchor='w')
        
        # Export format
        ttk.Label(frame, text="Export format:").grid(row=0, column=0, sticky='w', pady=5)
        self.export_var = tk.StringVar(value=self.config.get("sharing.export_format", "json"))
        ttk.Combobox(
            frame,
            textvariable=self.export_var,
            values=["json", "csv"],
            state='readonly'
        ).grid(row=0, column=1, padx=10)
        
        # Encrypt exports
        self.encrypt_var = tk.BooleanVar(value=self.config.get("sharing.encrypt_exports", True))
        ttk.Checkbutton(
            frame,
            text="Encrypt exports",
            variable=self.encrypt_var
        ).grid(row=1, column=0, columnspan=2, sticky='w', pady=5)
        
        ttk.Label(
            parent,
            text="🔧 Import/Export in Sprint 6\n"
                 "Backup in Sprint 8",
            foreground='gray',
            justify=tk.LEFT
        ).pack(pady=10)
    
    def _create_buttons(self):
        """Кнопки OK/Cancel."""
        btn_frame = ttk.Frame(self)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        ttk.Button(
            btn_frame,
            text="OK",
            command=self._save_settings
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Cancel",
            command=self.destroy
        ).pack(side=tk.RIGHT, padx=5)
    
    def _save_settings(self):
        """Сохранение настроек."""
        # Security
        self.config.set_clipboard_timeout(int(self.clipboard_var.get()))
        self.config.set("security.auto_lock_minutes", int(self.autolock_var.get()))
        
        # Appearance
        self.config.set_theme(self.theme_var.get())
        self.config.set_language(self.language_var.get())
        
        # Advanced
        self.config.set("sharing.export_format", self.export_var.get())
        self.config.set("sharing.encrypt_exports", self.encrypt_var.get())
        
        messagebox.showinfo("Settings", "Settings saved!")
        self.destroy()