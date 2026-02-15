"""
Виджет для ввода пароля с возможностью показать/скрыть.
"""

import tkinter as tk
from tkinter import ttk


class PasswordEntry(ttk.Frame):
    """
    Поле ввода пароля с кнопкой показать/скрыть.
    
    Особенности:
    - Маскировка ввода по умолчанию
    - Кнопка для временного показа пароля
    - Возможность очистки
    """
    
    def __init__(self, parent, show_password=True, **kwargs):
        """
        Args:
            parent: родительский виджет
            show_password: показывать ли пароль изначально
            **kwargs: параметры для Entry
        """
        super().__init__(parent)
        
        # Переменная состояния
        self.show_password = tk.BooleanVar(value=show_password)
        
        # Поле ввода
        self.entry = ttk.Entry(
            self, 
            show="" if show_password else "*",
            **kwargs
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Кнопка показать/скрыть
        self.toggle_btn = ttk.Button(
            self,
            text="👁️",
            width=3,
            command=self._toggle_visibility
        )
        self.toggle_btn.pack(side=tk.RIGHT, padx=(2, 0))
        
        # Привязываем события
        self.entry.bind('<FocusOut>', self._on_focus_out)
    
    def _toggle_visibility(self):
        """Переключение видимости пароля."""
        current = self.show_password.get()
        self.show_password.set(not current)
        
        if current:
            # Было показано - скрываем
            self.entry.config(show="*")
            self.toggle_btn.config(text="👁️")
        else:
            # Было скрыто - показываем
            self.entry.config(show="")
            self.toggle_btn.config(text="🔒")
    
    def _on_focus_out(self, event):
        """При потере фокуса - скрываем пароль."""
        self.entry.config(show="*")
        self.show_password.set(False)
        self.toggle_btn.config(text="👁️")
    
    def get(self) -> str:
        """Получить введенный пароль."""
        return self.entry.get()
    
    def set(self, value: str):
        """Установить значение."""
        self.entry.delete(0, tk.END)
        self.entry.insert(0, value)
    
    def clear(self):
        """Очистить поле."""
        self.entry.delete(0, tk.END)