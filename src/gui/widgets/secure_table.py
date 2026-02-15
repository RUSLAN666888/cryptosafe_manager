"""
Безопасная таблица для отображения записей.
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Dict, Any, Optional


class SecureTable(ttk.Frame):
    """
    Таблица для отображения записей из хранилища.
    
    Особенности:
    - Сортировка по колонкам
    - Выделение строк
    - Двойной клик для редактирования
    """
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent)
        
        # Определяем колонки
        self.columns = [
            ('id', 'ID', 50),
            ('title', 'Title', 150),
            ('username', 'Username', 150),
            ('url', 'URL', 200),
            ('created_at', 'Created', 150)
        ]
        
        # Создаем Treeview
        self.tree = ttk.Treeview(
            self,
            columns=[col[0] for col in self.columns],
            show='headings',
            selectmode='browse'
        )
        
        # Настраиваем колонки
        for col_id, col_name, width in self.columns:
            self.tree.heading(col_id, text=col_name)
            self.tree.column(col_id, width=width, minwidth=width//2)
        
        # Добавляем скроллбары
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Размещаем
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        # Настраиваем веса
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Привязываем события
        self.tree.bind('<Double-Button-1>', self._on_double_click)
        
        # Данные
        self._data = []
    
    def set_data(self, data: List[Dict[str, Any]]):
        """
        Заполнить таблицу данными.
        
        Args:
            data: Список словарей с данными
        """
        # Очищаем
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self._data = data
        
        # Добавляем новые данные
        for row in data:
            values = [row.get(col[0], '') for col in self.columns]
            self.tree.insert('', 'end', values=values, tags=(str(row.get('id', '')),))
    
    def get_selected(self) -> Optional[int]:
        """Получить ID выбранной записи."""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            if item['tags']:
                return int(item['tags'][0])
        return None
    
    def get_selected_row(self) -> Optional[Dict[str, Any]]:
        """Получить выбранную запись целиком."""
        selected_id = self.get_selected()
        if selected_id:
            for row in self._data:
                if row.get('id') == selected_id:
                    return row
        return None
    
    def _on_double_click(self, event):
        """Обработка двойного клика."""
        selected = self.get_selected()
        if selected:
            self.event_generate('<<RowDoubleClicked>>')
    
    def clear_selection(self):
        """Снять выделение."""
        self.tree.selection_remove(self.tree.selection())