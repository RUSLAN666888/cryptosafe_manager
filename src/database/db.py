"""
Модуль для работы с базой данных
"""

import sqlite3
import threading
from pathlib import Path
from contextlib import contextmanager
from src.core.events import event_bus, EventType

class Database:
    """Класс для работы с БД"""
    
    def __init__(self, db_path):
        """
        Подключение к базе данных
        
        db_path: путь к файлу базы (например, "/home/user/.cryptosafe/vault.db")
        """
        self.db_path = db_path
        self._connections = []  # пул соединений
        self._lock = threading.Lock()  # блокировка для потоков
        
        # Создаем папку для базы, если её нет
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        # Проверяем версию и мигрируем
        self._check_migration()
        
        # Создаем таблицы
        self._init_database()
    
    def _init_database(self):
        """Создание таблиц при первом запуске"""
        from .models import SCHEMA, SAMPLE_DATA
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Создаем таблицы
            cursor.executescript(SCHEMA)
            
            # Проверяем, нужно ли добавить тестовые данные
            cursor.execute("SELECT COUNT(*) FROM vault_entries")
            count = cursor.fetchone()[0]
            
            if count == 0:
                cursor.executescript(SAMPLE_DATA)
            
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Получить соединение из пула или создать новое"""
        conn = None

        # Пытаемся взять свободное соединение из пула
        with self._lock:
            if self._connections:
                conn = self._connections.pop()
        
        # Если нет свободных - создаем новое
        if conn is None:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row

        try:
            yield conn
        finally:
            # Возвращаем соединение в пул, а не закрываем
            with self._lock:
                self._connections.append(conn)

    def close_all(self):
        """Закрыть все соединения в пуле"""
        with self._lock:
            for conn in self._connections:
                conn.close()
            self._connections.clear()
    
    # ----- МЕТОДЫ ДЛЯ РАБОТЫ С ЗАПИСЯМИ -----
    
    def add_entry(self, title, username, encrypted_password, url="", notes="", tags=""):
        """Добавить новую запись"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO vault_entries 
                (title, username, encrypted_password, url, notes, tags)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, username, encrypted_password, url, notes, tags))
            conn.commit()

            entry_id = cursor.lastrowid

            event_bus.publish(
                EventType.ENTRY_ADDED,
                data={
                    'id': entry_id,
                    'title': title,
                    'username': username
                },
                source='Database.add_entry'
            )

            return cursor.lastrowid
    
    def get_all_entries(self):
        """Получить все записи"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, title, username, url, notes, tags, created_at
                FROM vault_entries
                ORDER BY title
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_entry(self, entry_id):
        """Получить одну запись по ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM vault_entries WHERE id = ?
            """, (entry_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_entry(self, entry_id, title, username, encrypted_password, url, notes, tags):
        """Обновить запись"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE vault_entries 
                SET title=?, username=?, encrypted_password=?, 
                    url=?, notes=?, tags=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            """, (title, username, encrypted_password, url, notes, tags, entry_id))
            conn.commit()
            success =  cursor.rowcount > 0

            if success:
                event_bus.publish(
                    EventType.ENTRY_UPDATED,
                    data={
                        'id': entry_id,
                        'title': title,
                        'username': username
                    },
                    source='Database.update_entry'
                )
            return success
        
    def delete_entry(self, entry_id):
        """Удалить запись"""

        entry = self.get_entry(entry_id)

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vault_entries WHERE id=?", (entry_id,))
            conn.commit()
            success =  cursor.rowcount > 0

            if success and entry:
                event_bus.publish(
                    EventType.ENTRY_DELETED,
                    data={
                        'id': entry_id,
                        'title': entry.get('title', 'unknown'),
                        'username': entry.get('username', 'unknown')
                    },
                    source='Database.delete_entry'
                )
            
            return success
    
    def search_entries(self, search_term):
        """Поиск записей"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            pattern = f"%{search_term}%"
            cursor.execute("""
                SELECT id, title, username, url, notes, tags, created_at
                FROM vault_entries
                WHERE title LIKE ? OR username LIKE ? OR url LIKE ? OR notes LIKE ?
                ORDER BY title
            """, (pattern, pattern, pattern, pattern))
            return [dict(row) for row in cursor.fetchall()]
    
    # ----- МЕТОДЫ ДЛЯ НАСТРОЕК -----
    
    def get_setting(self, key, default=None):
        """Получить настройку"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT setting_value FROM settings WHERE setting_key=?", (key,))
            row = cursor.fetchone()
            return row[0] if row else default
    
    def set_setting(self, key, value):
        """Установить настройку"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO settings (setting_key, setting_value) 
                VALUES (?, ?)
                ON CONFLICT(setting_key) 
                DO UPDATE SET setting_value=excluded.setting_value
            """, (key, value))
            conn.commit()

    def _check_migration(self):
        """Проверить версию базы и обновить при необходимости"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
        
            # Получаем текущую версию
            cursor.execute("PRAGMA user_version")
            current_version = cursor.fetchone()[0]
        
            if current_version < 1:
                # Версия 0 - создаем базу с нуля
                self._init_database()
                cursor.execute("PRAGMA user_version = 1")
        
            elif current_version < 2:
                # Миграция с версии 1 на 2 (для будущих спринтов)
                cursor.execute("ALTER TABLE vault_entries ADD COLUMN trash BOOLEAN DEFAULT 0")
                cursor.execute("PRAGMA user_version = 2")
        
            conn.commit()
    
    # ----- МЕТОДЫ ДЛЯ БЭКАПОВ (ЗАГЛУШКИ) -----

    def backup(self, backup_path=None):
        """
        Создать резервную копию базы данных
        Будет полностью реализовано в Sprint 8
        
        Args:
            backup_path: путь для сохранения бэкапа (если None - создать автоматически)
            
        Returns:
            bool: True если заглушка сработала
        """
        
        print(f"   Запрошен бэкап в: {backup_path or 'автоматический путь'}")

        # Здесь можно создать простую заглушку - скопировать файл
        if backup_path:
            import shutil
            try:
                shutil.copy2(self.db_path, backup_path)
                print(f"Создана копия: {backup_path}")
                return True
            except Exception as e:
                print(f"Ошибка копирования: {e}")
                return False
        
        return True  # заглушка всегда "успешна"
    
    def restore(self, backup_path):
        """
        Восстановить базу из резервной копии
        Будет полностью реализовано в Sprint 8
        
        Args:
            backup_path: путь к файлу бэкапа
            
        Returns:
            bool: True если заглушка сработала
        """
        print(f"Запрошено восстановление из: {backup_path}")
        
        # Проверяем, что файл существует
        if not Path(backup_path).exists():
            print(f"Файл бэкапа не найден: {backup_path}")
            return False
        
        # Закрываем все соединения перед восстановлением
        self.close_all()
        
        # Просто копируем файл обратно
        import shutil
        try:
            # Создаем бэкап текущей базы на всякий случай
            current_backup = self.db_path + ".before_restore"
            shutil.copy2(self.db_path, current_backup)
            print(f"Создан бэкап текущей базы: {current_backup}")
            
            # Восстанавливаем
            shutil.copy2(backup_path, self.db_path)
            print(f"База восстановлена из: {backup_path}")
            
            # Переинициализируем соединение
            self._init_database()
            
            return True
        except Exception as e:
            print(f"Ошибка восстановления: {e}")
            return False