"""
State Manager - управление состоянием приложения.
Следит за сессией, буфером обмена и бездействием.
"""

import time
import threading
from datetime import datetime, timedelta
from typing import Optional, Any, Dict
from src.core.events import event_bus, EventType


class StateManager:
    """
    Менеджер состояния приложения.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self):
        """Инициализация состояния."""
        if self._initialized:
            return
        
        self._initialized = True
        self._lock = threading.RLock()  # для потокобезопасности
        
        # ---------- СЕССИЯ ПОЛЬЗОВАТЕЛЯ ----------
        self._session = {
            'is_logged_in': False,
            'username': None,
            'login_time': None,
            'last_activity': None,
            'session_id': None
        }
        
        # ---------- БУФЕР ОБМЕНА ----------
        self._clipboard = {
            'content': None,         
            'plaintext': None,         
            'timer_start': None,
            'timeout': 30,              # по умолчанию 30 сек
            'timer_thread': None,
            'is_running': False
        }
        
        # ---------- ТАЙМЕР БЕЗДЕЙСТВИЯ ----------
        self._inactivity = {
            'last_action': time.time(),
            'auto_lock_minutes': 5,      # по умолчанию 5 мин
            'is_locked': False,
            'check_thread': None,
            'check_interval': 60          # проверять каждую минуту
        }
    
        # Запускаем фоновые потоки
        self._start_inactivity_checker()
    
    # ========== МЕТОДЫ ДЛЯ СЕССИИ ==========
    
    def login(self, username: str) -> None:
        """Отметить вход пользователя."""
        with self._lock:
            self._session.update({
                'is_logged_in': True,
                'username': username,
                'login_time': datetime.now(),
                'last_activity': datetime.now(),
                'session_id': f"session_{int(time.time())}"
            })
        
        # Публикуем событие
        event_bus.publish(
            EventType.USER_LOGGED_IN,
            data={'username': username},
            source='StateManager'
        )
        
        print(f"[State] Пользователь {username} вошел в систему")
    
    def logout(self) -> None:
        """Отметить выход пользователя."""
        with self._lock:
            username = self._session['username']
            self._session.update({
                'is_logged_in': False,
                'username': None,
                'login_time': None,
                'last_activity': None,
                'session_id': None
            })
            
            # При выходе очищаем буфер
            self.clear_clipboard(reason='logout')
        
        # Публикуем событие
        event_bus.publish(
            EventType.USER_LOGGED_OUT,
            data={'username': username},
            source='StateManager'
        )
        
        print(f"[State] Пользователь {username} вышел")
    
    def is_logged_in(self) -> bool:
        """Проверить, вошел ли пользователь."""
        with self._lock:
            return self._session['is_logged_in']
    
    def get_current_user(self) -> Optional[str]:
        """Получить имя текущего пользователя."""
        with self._lock:
            return self._session['username']
    
    def update_activity(self) -> None:
        """Обновить время последнего действия."""
        with self._lock:
            self._session['last_activity'] = datetime.now()
            self._inactivity['last_action'] = time.time()
    
    # ========== МЕТОДЫ ДЛЯ БУФЕРА ОБМЕНА ==========
    
    def set_clipboard(self, content: str, timeout: Optional[int] = None) -> None:
        """
        Установить содержимое буфера обмена.
        
        Args:
            content: Текст для копирования
            timeout: Таймаут в секундах (None = использовать настройки)
        """
        with self._lock:
            # Останавливаем старый таймер
            self._stop_clipboard_timer()
            
            # Сохраняем содержимое
            self._clipboard['plaintext'] = content
            self._clipboard['timer_start'] = time.time()
            self._clipboard['timeout'] = timeout or self._clipboard['timeout']
            self._clipboard['is_running'] = True
            
            # Запускаем новый таймер
            self._start_clipboard_timer()
        
        # Публикуем событие
        event_bus.publish(
            EventType.CLIPBOARD_COPIED,
            data={'length': len(content), 'timeout': self._clipboard['timeout']},
            source='StateManager'
        )
        
        print(f"[State] Скопировано в буфер ({self._clipboard['timeout']}с)")
    
    def get_clipboard(self) -> Optional[str]:
        """Получить содержимое буфера (если не истекло время)."""
        with self._lock:
            if not self._clipboard['is_running']:
                return None
            
            # Проверяем, не истекло ли время
            elapsed = time.time() - self._clipboard['timer_start']
            if elapsed > self._clipboard['timeout']:
                self.clear_clipboard(reason='timeout')
                return None
            
            return self._clipboard['plaintext']
    
    def get_clipboard_remaining(self) -> int:
        """Сколько секунд осталось до очистки буфера."""
        with self._lock:
            if not self._clipboard['is_running']:
                return 0
            
            elapsed = time.time() - self._clipboard['timer_start']
            remaining = self._clipboard['timeout'] - int(elapsed)
            return max(0, remaining)
    
    def clear_clipboard(self, reason: str = 'manual') -> None:
        """Очистить буфер обмена."""
        with self._lock:
            self._stop_clipboard_timer()
            
            # Реально очищаем память!
            if self._clipboard['plaintext']:
                # В Sprint 4 добавим secure_zero_memory
                self._clipboard['plaintext'] = None
            
            self._clipboard['content'] = None
            self._clipboard['timer_start'] = None
            self._clipboard['is_running'] = False
        
        # Публикуем событие
        event_bus.publish(
            EventType.CLIPBOARD_CLEARED,
            data={'reason': reason},
            source='StateManager'
        )
        
        print(f"[State] 🧹 Буфер очищен ({reason})")
    
    def _start_clipboard_timer(self) -> None:
        """Запустить таймер для буфера обмена."""
        def timer_func():
            time.sleep(self._clipboard['timeout'])
            self.clear_clipboard(reason='timeout')
        
        self._clipboard['timer_thread'] = threading.Thread(target=timer_func)
        self._clipboard['timer_thread'].daemon = True
        self._clipboard['timer_thread'].start()
    
    def _stop_clipboard_timer(self) -> None:
        """Остановить таймер буфера."""
        # Поток сам завершится, просто сбрасываем флаги
        self._clipboard['is_running'] = False
        self._clipboard['timer_thread'] = None
    
    # ========== МЕТОДЫ ДЛЯ ТАЙМЕРА БЕЗДЕЙСТВИЯ ==========
    
    def _start_inactivity_checker(self) -> None:
        """Запустить проверку бездействия (фоном)."""
        def checker():
            while True:
                time.sleep(self._inactivity['check_interval'])
                self._check_inactivity()
        
        self._inactivity['check_thread'] = threading.Thread(target=checker)
        self._inactivity['check_thread'].daemon = True
        self._inactivity['check_thread'].start()
    
    def _check_inactivity(self) -> None:
        """Проверить, не прошло ли слишком много времени без действий."""
        with self._lock:
            if not self._session['is_logged_in']:
                return  # нечего блокировать, если не вошли
            
            elapsed = time.time() - self._inactivity['last_action']
            minutes = elapsed / 60
            
            if minutes >= self._inactivity['auto_lock_minutes']:
                self._auto_lock()
    
    def _auto_lock(self) -> None:
        """Автоматическая блокировка при бездействии."""
        with self._lock:
            self._inactivity['is_locked'] = True
            # Очищаем буфер при блокировке
            self.clear_clipboard(reason='auto_lock')
        
        print(f"[State] Автоблокировка через {self._inactivity['auto_lock_minutes']}мин бездействия")
        
        # Здесь можно вызвать событие для GUI
        event_bus.publish(
            EventType.USER_LOGGED_OUT,  # переиспользуем событие выхода
            data={'reason': 'inactivity'},
            source='StateManager.auto_lock'
        )
    
    def is_locked(self) -> bool:
        """Проверить, заблокировано ли приложение."""
        with self._lock:
            return self._inactivity['is_locked']
    
    def unlock(self) -> None:
        """Разблокировать приложение."""
        with self._lock:
            self._inactivity['is_locked'] = False
            self._inactivity['last_action'] = time.time()
        
        print("[State] Приложение разблокировано")
    
    def set_auto_lock_minutes(self, minutes: int) -> None:
        """Установить время автоблокировки."""
        with self._lock:
            self._inactivity['auto_lock_minutes'] = minutes
    
    # ========== МЕТОДЫ ДЛЯ НАСТРОЕК ==========
    
    def get_state(self) -> Dict[str, Any]:
        """Получить полное состояние (для отладки)."""
        with self._lock:
            return {
                'session': self._session.copy(),
                'clipboard': {
                    'remaining': self.get_clipboard_remaining(),
                    'timeout': self._clipboard['timeout'],
                    'is_running': self._clipboard['is_running']
                },
                'inactivity': {
                    'auto_lock_minutes': self._inactivity['auto_lock_minutes'],
                    'is_locked': self._inactivity['is_locked']
                }
            }
    
    def load_from_db(self, db):
        """Загрузить состояние из базы данных."""
        try:
            # Загружаем настройки
            self._clipboard['timeout'] = int(
                db.get_setting('clipboard_timeout', '30')
            )
            self._inactivity['auto_lock_minutes'] = int(
                db.get_setting('auto_lock_minutes', '5')
            )
            
            print("[State] Состояние загружено из БД")
        except Exception as e:
            print(f"[State] Ошибка загрузки: {e}")
    
    def save_to_db(self, db):
        """Сохранить состояние в базу данных."""
        try:
            db.set_setting('clipboard_timeout', str(self._clipboard['timeout']))
            db.set_setting('auto_lock_minutes', str(self._inactivity['auto_lock_minutes']))
            
            print("[State] Состояние сохранено в БД")
        except Exception as e:
            print(f"[State] Ошибка сохранения: {e}")


# Глобальный экземпляр
state_manager = StateManager()