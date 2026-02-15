"""
Система событий (Event Bus).
Позволяет компонентам общаться, не зная друг о друге.
"""

import threading
from typing import Dict, List, Callable, Any
from enum import Enum


class EventType(Enum):
    """Типы событий в системе."""
    # События записей
    ENTRY_ADDED = "entry_added"
    ENTRY_UPDATED = "entry_updated"
    ENTRY_DELETED = "entry_deleted"
    
    # События пользователя
    USER_LOGGED_IN = "user_logged_in"
    USER_LOGGED_OUT = "user_logged_out"
    
    # События буфера обмена (для Sprint 4)
    CLIPBOARD_COPIED = "clipboard_copied"
    CLIPBOARD_CLEARED = "clipboard_cleared"


class Event:
    """Класс события."""
    
    def __init__(self, event_type: EventType, data: Any = None, source: str = None):
        """
        Args:
            event_type: Тип события
            data: Данные события (например, id записи)
            source: Источник события (для отладки)
        """
        self.type = event_type
        self.data = data
        self.source = source
        self.timestamp = None  # будет установлено при публикации


class EventBus:
    """
    Шина событий.
    Хранит подписчиков и рассылает события.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        """Синглтон - один объект на всю программу."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._subscribers = {}
                cls._instance._async_pool = None  # для асинхронных задач
            return cls._instance
    
    def subscribe(self, event_type: EventType, callback: Callable, async_mode: bool = False):
        """
        Подписаться на событие.
        
        Args:
            event_type: Тип события
            callback: Функция, которая будет вызвана при событии
            async_mode: Вызывать асинхронно (в отдельном потоке)
        """
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        
        self._subscribers[event_type].append({
            'callback': callback,
            'async': async_mode
        })
        
        print(f"[EventBus] Новый подписчик на {event_type.value}")
    
    def unsubscribe(self, event_type: EventType, callback: Callable):
        """Отписаться от события."""
        if event_type in self._subscribers:
            self._subscribers[event_type] = [
                s for s in self._subscribers[event_type]
                if s['callback'] != callback
            ]
    
    def publish(self, event_type: EventType, data: Any = None, source: str = None):
        """
        Опубликовать событие.
        
        Args:
            event_type: Тип события
            data: Данные события
            source: Источник
        """
        from datetime import datetime
        
        event = Event(event_type, data, source)
        event.timestamp = datetime.now()
        
        print(f"[EventBus] Событие: {event_type.value}")
        
        if event_type in self._subscribers:
            for subscriber in self._subscribers[event_type]:
                try:
                    if subscriber['async']:
                        # Асинхронный вызов (в отдельном потоке)
                        self._call_async(subscriber['callback'], event)
                    else:
                        # Синхронный вызов
                        subscriber['callback'](event)
                except Exception as e:
                    print(f"[EventBus] Ошибка в подписчике: {e}")
    
    def _call_async(self, callback: Callable, event: Event):
        """Вызвать callback асинхронно."""
        def wrapper():
            try:
                callback(event)
            except Exception as e:
                print(f"[EventBus] Асинхронная ошибка: {e}")
        
        thread = threading.Thread(target=wrapper)
        thread.daemon = True
        thread.start()


# Глобальный экземпляр шины (удобно для импорта)
event_bus = EventBus()