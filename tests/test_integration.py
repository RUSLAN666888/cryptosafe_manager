"""
Интеграционные тесты - проверяют работу всех компонентов вместе.
"""

import pytest
import tkinter as tk
from pathlib import Path
from src.core.config import Config
from src.database.db import Database
from src.core.crypto.AES256Placeholder import AES256Placeholder
from src.gui.main_window import MainWindow
from src.gui.dialogs.first_run_wizard import FirstRunWizard


class TestIntegration:
    """Интеграционные тесты."""
    
    @pytest.fixture
    def temp_config(self):
        """Фикстура: временная конфигурация."""
        config = Config()
        config.set("first_run", True)  # для теста первого запуска
        return config
    
    @pytest.fixture
    def temp_db(self, tmp_path):
        """Фикстура: временная база данных."""
        db_path = tmp_path / "test_vault.db"
        return Database(str(db_path))
    
    def test_first_run_wizard_creation(self, temp_config):
        """Тест: создание мастера первого запуска."""
        root = tk.Tk()
        root.withdraw()  # прячем окно
        
        wizard = FirstRunWizard(root)
        
        assert wizard is not None
        assert wizard.title() == "First Run Setup"
        
        root.destroy()
    
    def test_config_loading(self, temp_config):
        """Тест: загрузка конфигурации."""
        # Устанавливаем тестовые значения
        temp_config.set("test_key", "test_value")
        temp_config.set_database_path("/test/path.db")
        
        # Проверяем загрузку
        assert temp_config.get("test_key") == "test_value"
        assert temp_config.get_database_path() == "/test/path.db"
    
    def test_database_with_crypto(self, temp_db):
        """Тест: база данных + шифрование."""
        crypto = AES256Placeholder()
        key = crypto.generate_key()
        
        # Шифруем данные
        plaintext = b"secret_password"
        encrypted = crypto.encrypt(plaintext, key)
        
        # Сохраняем в БД
        entry_id = temp_db.add_entry(
            title="Test",
            username="user",
            encrypted_password=encrypted
        )
        
        # Читаем из БД
        entry = temp_db.get_entry(entry_id)
        
        # Расшифровываем
        decrypted = crypto.decrypt(entry['encrypted_password'], key)
        
        assert decrypted == plaintext
    
    def test_main_window_creation(self):
        """Тест: создание главного окна."""
        root = tk.Tk()
        root.withdraw()
        
        # Создаем окно (но не запускаем mainloop)
        window = MainWindow()
        
        assert window is not None
        assert window.root.title() == "CryptoSafe Manager"
        
        root.destroy()