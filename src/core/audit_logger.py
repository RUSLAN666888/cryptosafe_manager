"""
Заглушка для аудит логов.
Подписывается на события и записывает их.
"""

from datetime import datetime
from src.core.events import event_bus, EventType


class AuditLogger:
    """
    Логгер аудита.
    В Sprint 1 - просто заглушка, в Sprint 5 - полноценный лог.
    """
    
    def __init__(self):
        """Инициализация и подписка на события."""
        print("📋 [AuditLogger] Инициализация...")
        
        # Подписываемся на события записей
        event_bus.subscribe(EventType.ENTRY_ADDED, self.on_entry_added)
        event_bus.subscribe(EventType.ENTRY_UPDATED, self.on_entry_updated)
        event_bus.subscribe(EventType.ENTRY_DELETED, self.on_entry_deleted)
        
        # Подписываемся на события пользователя
        event_bus.subscribe(EventType.USER_LOGGED_IN, self.on_user_logged_in)
        event_bus.subscribe(EventType.USER_LOGGED_OUT, self.on_user_logged_out)
        
        # Подписываемся на события буфера (для Sprint 4)
        event_bus.subscribe(EventType.CLIPBOARD_COPIED, self.on_clipboard_copied)
        event_bus.subscribe(EventType.CLIPBOARD_CLEARED, self.on_clipboard_cleared)
        
        print("[AuditLogger] Готов к записи логов")
    
    def on_entry_added(self, event):
        """Запись о добавлении пароля."""
        entry_id = event.data.get('id') if event.data else 'unknown'
        self._write_log(f"Пароль добавлен [ID: {entry_id}]")
    
    def on_entry_updated(self, event):
        """Запись об обновлении пароля."""
        entry_id = event.data.get('id') if event.data else 'unknown'
        self._write_log(f"Пароль обновлен [ID: {entry_id}]")
    
    def on_entry_deleted(self, event):
        """Запись об удалении пароля."""
        entry_id = event.data if isinstance(event.data, (int, str)) else 'unknown'
        self._write_log(f"Пароль удален [ID: {entry_id}]")
    
    def on_user_logged_in(self, event):
        """Запись о входе пользователя."""
        username = event.data.get('username') if event.data else 'unknown'
        self._write_log(f"Вход в систему: {username}")
    
    def on_user_logged_out(self, event):
        """Запись о выходе пользователя."""
        username = event.data.get('username') if event.data else 'unknown'
        self._write_log(f"Выход из системы: {username}")
    
    def on_clipboard_copied(self, event):
        """Запись о копировании в буфер."""
        entry_id = event.data.get('id') if event.data else 'unknown'
        self._write_log(f"Пароль скопирован [ID: {entry_id}]")
    
    def on_clipboard_cleared(self, event):
        """Запись об очистке буфера."""
        self._write_log(f"Буфер обмена очищен")
    
    def _write_log(self, message: str):
        """
        Запись в лог.
        В Sprint 1 - просто печать в консоль.
        В Sprint 5 - запись в базу с подписью.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[AUDIT] {timestamp} - {message}")
        
        # Здесь в Sprint 5 будет запись в БД с подписью
        self._stub_save_to_db(message)
    
    def _stub_save_to_db(self, message: str):
        """Заглушка для сохранения в БД."""
        # В Sprint 5 здесь будет реальное сохранение
        pass