"""
Менеджер конфигурации (настроек) приложения
Находится в core/, потому что настройки - часть бизнес-логики
"""

import os
import json
from pathlib import Path

class Config:
    """
    Класс для работы с настройками программы
    
    Что храним:
    - Путь к базе данных (database path)
    - Настройки шифрования (encryption settings) - пока заглушки
    - Предпочтения пользователя (user preferences)
    - Запас на будущие спринты (future settings)
    """
    
    def __init__(self):
        # Определяем папку для хранения настроек (в домашней директории)
        # На Windows: C:\Users\Имя\.cryptosafe\
        # На Mac/Linux: /Users/Имя/.cryptosafe/
        self.app_folder = Path.home() / ".cryptosafe"
        
        # Создаем папку, если её нет
        os.makedirs(self.app_folder, exist_ok=True)
        
        # Путь к файлу с настройками
        self.config_file = self.app_folder / "config.json"
        
        # Загружаем или создаем настройки
        self.settings = self._load_settings()
    
    def _load_settings(self):
        """
        Загрузить настройки из JSON файла
        Если файла нет - создать с настройками по умолчанию
        """
        # Настройки по умолчанию (default settings)
        default_settings = {
            # ------------------------------------------------------
            # 1. DATABASE PATH - где хранить базу данных
            # ------------------------------------------------------
            "database": {
                "path": str(self.app_folder / "vault.db"),  # путь к базе
                "backup_path": str(self.app_folder / "backups"),  # для бэкапов
                "connection_timeout": 5  # таймаут подключения (сек)
            },
            
            # ------------------------------------------------------
            # 2. ENCRYPTION SETTINGS - настройки шифрования
            # ------------------------------------------------------
            "encryption": {
                "algorithm": "AES-256-GCM",  # алгоритм (будем использовать)
                "key_length": 32,  # длина ключа в байтах (256 бит)
                "iterations": 100000,  # для будущего Argon2
                "memory_cost": 1024,  # для будущего Argon2
                "parallelism": 4  # для будущего Argon2
            },
            
            # ------------------------------------------------------
            # 3. USER PREFERENCES - предпочтения пользователя
            # ------------------------------------------------------
            "user": {
                "theme": "default",  # тема оформления
                "language": "ru",  # язык интерфейса
                "auto_start": False,  # запуск при старте системы
                "minimize_to_tray": True  # сворачивать в трей
            },
            
            # ------------------------------------------------------
            # 4. FUTURE SETTINGS - для следующих спринтов
            # ------------------------------------------------------
            "security": {
                "clipboard_timeout": 30,  # ДЛЯ SPRINT 4: через сколько чистить буфер
                "auto_lock_minutes": 5,  # ДЛЯ SPRINT 7: автоблокировка
                "panic_key": "Ctrl+Alt+P",  # ДЛЯ SPRINT 7: "паническая кнопка"
                "audit_log": True,  # ДЛЯ SPRINT 5: вести журнал
                "memory_wipe": True  # ДЛЯ SPRINT 7: затирать память
            },
            
            # ------------------------------------------------------
            # 5. IMPORT/EXPORT - для спринта 6
            # ------------------------------------------------------
            "sharing": {
                "export_format": "json",  # формат экспорта
                "encrypt_exports": True,  # шифровать при экспорте
                "qr_code_size": 300  # размер QR-кода
            }
        }
        
        # Пробуем загрузить существующий файл
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Ошибка загрузки настроек: {e}")
                print("Использую настройки по умолчанию")
                return default_settings
        else:
            # Файла нет - создаем с настройками по умолчанию
            self._save_settings(default_settings)
            return default_settings
    
    def _save_settings(self, settings):
        """Сохранить настройки в JSON файл"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")
    
    # --------------------------------------------------------------
    # МЕТОДЫ ДЛЯ ПОЛУЧЕНИЯ НАСТРОЕК
    # --------------------------------------------------------------
    
    # 1. DATABASE PATH методы
    def get_database_path(self):
        """Вернуть путь к базе данных"""
        return self.settings["database"]["path"]
    
    def get_backup_path(self):
        """Вернуть путь для бэкапов"""
        return self.settings["database"]["backup_path"]
    
    # 2. ENCRYPTION SETTINGS методы
    def get_encryption_algorithm(self):
        """Вернуть алгоритм шифрования"""
        return self.settings["encryption"]["algorithm"]
    
    def get_key_length(self):
        """Вернуть длину ключа"""
        return self.settings["encryption"]["key_length"]
    
    def get_argon2_params(self):
        """Вернуть параметры для Argon2 (для спринта 2)"""
        return {
            "iterations": self.settings["encryption"]["iterations"],
            "memory_cost": self.settings["encryption"]["memory_cost"],
            "parallelism": self.settings["encryption"]["parallelism"]
        }
    
    # 3. USER PREFERENCES методы
    def get_theme(self):
        """Вернуть тему оформления"""
        return self.settings["user"]["theme"]
    
    def get_language(self):
        """Вернуть язык интерфейса"""
        return self.settings["user"]["language"]
    
    # 4. FUTURE SETTINGS методы (для следующих спринтов)
    def get_clipboard_timeout(self):
        """ДЛЯ SPRINT 4: получить таймаут буфера обмена"""
        return self.settings["security"]["clipboard_timeout"]
    
    def get_auto_lock_minutes(self):
        """ДЛЯ SPRINT 7: получить время автоблокировки"""
        return self.settings["security"]["auto_lock_minutes"]
    
    def get_panic_key(self):
        """ДЛЯ SPRINT 7: получить комбинацию для панической кнопки"""
        return self.settings["security"]["panic_key"]
    
    def is_audit_log_enabled(self):
        """ДЛЯ SPRINT 5: включен ли аудит"""
        return self.settings["security"]["audit_log"]
    
    def is_memory_wipe_enabled(self):
        """ДЛЯ SPRINT 7: затирать ли память"""
        return self.settings["security"]["memory_wipe"]
    
    # --------------------------------------------------------------
    # МЕТОДЫ ДЛЯ ИЗМЕНЕНИЯ НАСТРОЕК
    # --------------------------------------------------------------
    
    def set_database_path(self, new_path):
        """Изменить путь к базе данных"""
        self.settings["database"]["path"] = new_path
        self._save_settings(self.settings)
    
    def set_clipboard_timeout(self, seconds):
        """Изменить таймаут буфера обмена"""
        self.settings["security"]["clipboard_timeout"] = seconds
        self._save_settings(self.settings)
    
    def set_theme(self, theme_name):
        """Изменить тему"""
        self.settings["user"]["theme"] = theme_name
        self._save_settings(self.settings)
    
    def set_language(self, lang_code):
        """Изменить язык"""
        self.settings["user"]["language"] = lang_code
        self._save_settings(self.settings)
    
    # --------------------------------------------------------------
    # УНИВЕРСАЛЬНЫЕ МЕТОДЫ
    # --------------------------------------------------------------
    
    def get(self, key_path, default=None):
        """
        Универсальный метод получения настройки по пути
        
        Пример:
        config.get("database.path") -> вернет путь к базе
        config.get("security.clipboard_timeout") -> вернет 30
        """
        keys = key_path.split('.')
        value = self.settings
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    def set(self, key_path, value):
        """
        Универсальный метод изменения настройки
        """
        keys = key_path.split('.')
        target = self.settings
        
        # Идем по всем ключам, кроме последнего
        for key in keys[:-1]:
            if key not in target:
                target[key] = {}
            target = target[key]
        
        # Устанавливаем значение для последнего ключа
        target[keys[-1]] = value
        
        # Сохраняем
        self._save_settings(self.settings)