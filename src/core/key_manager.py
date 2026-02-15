"""
Управление ключами и мастер-паролем.
Заглушка для Sprint 1, полная реализация в Sprint 2.
"""

import os
import secrets
import hashlib
from typing import Optional, Tuple
from src.core.secure_memory import secure_zero_memory, SecureBytes 

class KeyManager:
    """
    Менеджер ключей.
    
    Отвечает за:
    - Производные ключи из мастер-пароля
    - Хранение параметров ключей
    - Безопасную работу с ключами в памяти
    """
    
    def __init__(self):
        """Инициализация менеджера ключей."""
        self._current_key = None  # Текущий ключ в памяти
        self._salt = None  # Соль для KDF
        self.db = None  # Ссылка на базу данных (будет в Sprint 2)
    
    def derive_key(self, password: str, salt: Optional[bytes] = None) -> Tuple[bytes, bytes]:
        """
        ПРОСТАЯ ВРЕМЕННАЯ ВЕРСИЯ для Sprint 1.
        Будет заменена на Argon2 в Sprint 2.
    
        Производный ключ из пароля через PBKDF2.
    
        Args:
            password: Мастер-пароль пользователя
            salt: Соль (если None - генерируется новая)
        
        Returns:
            Tuple[bytes, bytes]: (ключ, соль)
        """
        # 1. Преобразуем строку в изменяемый bytearray
        pwd_bytes = bytearray(password.encode('utf-8'))
    
        try:
            # 2. Генерируем соль, если не передана
            if salt is None:
                salt = secrets.token_bytes(16)
        
            # 3. Создаем ключ через PBKDF2
            key = hashlib.pbkdf2_hmac(
                'sha256',
                pwd_bytes,  # используем bytearray (можно и bytes, но pwd_bytes уже есть)
                salt,
                iterations=100000,
                dklen=32
            )
        
            # 4. Сохраняем копии в менеджере
            self._current_key = bytearray(key)  # сохраняем как изменяемый
            self._salt = bytearray(salt)        # сохраняем соль
        
            # 5. Возвращаем неизменяемые копии для использования
            return bytes(self._current_key), bytes(self._salt)
        
        finally:
            # 6. ВАЖНО: затираем пароль из памяти!
            secure_zero_memory(pwd_bytes)
        
            # 7. Затираем временный ключ (если создавался)
            if 'key' in locals() and key:
                temp_key = bytearray(key)
                secure_zero_memory(temp_key)
    
    def store_key(self, key_id: str, key_data: dict) -> None:
        """
        Сохранить параметры ключа в базу данных.
        ЗАГЛУШКА для Sprint 1.
        
        Args:
            key_id: Идентификатор ключа
            key_data: Данные ключа (соль, параметры)
        """
        print(f"[Stub] store_key({key_id}) будет реализован в Sprint 2")
    
    def load_key(self, key_id: str) -> Optional[dict]:
        """
        Загрузить параметры ключа из базы данных.
        ЗАГЛУШКА для Sprint 1.
        
        Args:
            key_id: Идентификатор ключа
            
        Returns:
            Optional[dict]: Данные ключа или None
        """
        print(f"[Stub] load_key({key_id}) будет реализован в Sprint 2")
        return None
    
    def get_current_key(self) -> Optional[bytes]:
        """
        Получить текущий ключ из памяти.
        
        Returns:
            Optional[bytes]: Ключ или None
        """
        return bytes(self._current_key)
    
   