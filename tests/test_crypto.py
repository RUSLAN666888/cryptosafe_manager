"""
Тесты для криптографических модулей.
"""

import pytest
from src.core.crypto.AES256Placeholder import AES256Placeholder
from src.core.crypto.abstract import EncryptionService


class TestPlaceholderCrypto:
    """Тесты для плейсхолдера шифрования."""
    
    @pytest.fixture
    def crypto(self):
        """Фикстура: создает экземпляр шифровальщика."""
        return AES256Placeholder()
    
    @pytest.fixture
    def key(self, crypto):
        """Фикстура: генерирует ключ."""
        return crypto.generate_key()
    
    def test_encrypt_decrypt(self, crypto, key):
        """Тест: шифрование и расшифровка."""
        original = b"secret password 123"
        
        encrypted = crypto.encrypt(original, key)
        decrypted = crypto.decrypt(encrypted, key)
        
        assert decrypted == original
        assert encrypted != original  
    
    def test_different_keys(self, crypto):
        """Тест: разные ключи дают разный результат."""
        data = b"test data"
        key1 = crypto.generate_key()
        key2 = crypto.generate_key()
        
        enc1 = crypto.encrypt(data, key1)
        enc2 = crypto.encrypt(data, key2)
        
        assert enc1 != enc2
    
    def test_key_length_validation(self, crypto):
        """Тест: проверка длины ключа."""
        short_key = b"too_short"  # меньше 32 байт
        data = b"test"
        
        with pytest.raises(ValueError, match="Ключ должен быть минимум 32 байт"):
            crypto.encrypt(data, short_key)
    
    def test_generate_key_length(self, crypto):
        """Тест: генерация ключа правильной длины."""
        key = crypto.generate_key()
        assert len(key) == 32  # 256 бит = 32 байта
    
    def test_nonce_included(self, crypto, key):
        """Тест: nonce включен в результат."""
        data = b"test"
        encrypted = crypto.encrypt(data, key)
        
        # Первые 12 байт - nonce
        nonce = encrypted[:12]
        assert len(nonce) == 12
        
        # Остальное - зашифрованные данные
        ciphertext = encrypted[12:]
        assert len(ciphertext) == len(data)
    
    def test_encrypt_empty_data(self, crypto, key):
        """Тест: шифрование пустых данных."""
        encrypted = crypto.encrypt(b"", key)
        decrypted = crypto.decrypt(encrypted, key)
        assert decrypted == b""
    
    def test_inheritance(self, crypto):
        """Тест: наследование от абстрактного класса."""
        assert isinstance(crypto, EncryptionService)