"""
Заглушка для просмотра аудит логов (Sprint 5).
"""

import tkinter as tk
from tkinter import ttk


class AuditLogViewer(ttk.Frame):
    """
    Просмотрщик аудит логов.
    ЗАГЛУШКА для Sprint 1.
    """
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent)
        
        label = ttk.Label(
            self, 
            text="🔧 Audit Log Viewer будет реализован в Sprint 5",
            font=('Arial', 14)
        )
        label.pack(expand=True)
        
        # Плейсхолдер для будущего функционала
        ttk.Label(
            self,
            text="Здесь будут отображаться все действия с паролями"
        ).pack(pady=10)
        
        # Кнопка закрытия
        ttk.Button(
            self,
            text="Close",
            command=self._close
        ).pack(pady=20)
    
    def _close(self):
        """Закрыть окно."""
        self.master.destroy()