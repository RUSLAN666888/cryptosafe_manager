"""
Абстрактный базовый класс для всех шифровальных сервисов.
Определяет интерфейс, который должны реализовать все конкретные шифровальщики.
"""

from abc import ABC, abstractmethod

class EncryptionService(ABC):
    """
    Абстрактный класс, задающий интерфейс для шифрования.
    
    Все конкретные реализации (XOR, AES, и т.д.) должны наследоваться от этого класса
    и реализовывать все его абстрактные методы.
    """
    
    @abstractmethod
    def encrypt(self, data: bytes, key: bytes) -> bytes:
        """
        Зашифровать данные.
        
        Args:
            data (bytes): Данные для шифрования (в байтах)
            key (bytes): Ключ шифрования
            
        Returns:
            bytes: Зашифрованные данные
            
        Raises:
            ValueError: Если ключ не подходит
        """
        pass
    
    @abstractmethod
    def decrypt(self, ciphertext: bytes, key: bytes) -> bytes:
        """
        Расшифровать данные.
        
        Args:
            ciphertext (bytes): Зашифрованные данные
            key (bytes): Ключ для расшифровки
            
        Returns:
            bytes: Расшифрованные данные
            
        Raises:
            ValueError: Если ключ не подходит или данные повреждены
        """
        pass
    
    