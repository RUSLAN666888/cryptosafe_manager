"""
Тесты для модуля database.
"""

import sys
import pytest
import sqlite3
import os
from pathlib import Path




from src.database.db import Database
from src.database.models import SCHEMA

class TestDatabase:
    """Тесты для класса Database."""
    
    @pytest.fixture
    def temp_db(self, tmp_path):
        """Создает новую чистую базу для каждого теста"""
        db_path = tmp_path / "test.db"
        
        # Удаляем старую базу если существует
        if db_path.exists():
            db_path.unlink()
        
        # Создаем новую базу
        db = Database(str(db_path))
        
        # Дополнительно очищаем sample data
        with db._get_connection() as conn:
            conn.execute("DELETE FROM vault_entries")
            conn.execute("DELETE FROM sqlite_sequence WHERE name='vault_entries'")
            conn.commit()
        
        yield db
        
        # Закрываем соединения
        db.close_all()
        
        # Удаляем файл после теста
        if db_path.exists():
            db_path.unlink()
    
    def test_database_creation(self, temp_db):
        """Тест: создание базы данных."""
        # Проверяем, что файл создался
        assert Path(temp_db.db_path).exists()
        
        # Проверяем, что таблицы создались
        with temp_db._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            assert 'vault_entries' in tables
            assert 'audit_log' in tables
            assert 'settings' in tables
            assert 'key_store' in tables
    
    def test_add_entry(self, temp_db):
        """Тест: добавление записи."""
        entry_id = temp_db.add_entry(
            title="Test Site",
            username="testuser",
            encrypted_password=b"encrypted123",
            url="https://test.com",
            notes="Test notes",
            tags='["test"]'
        )
        
        assert entry_id > 0
        
        # Проверяем, что запись добавилась
        entry = temp_db.get_entry(entry_id)
        assert entry is not None
        assert entry['title'] == "Test Site"
        assert entry['username'] == "testuser"
    
    def test_get_all_entries(self, temp_db):
        """Тест: получение всех записей."""
    
        # Очищаем и принудительно закрываем все соединения
        with temp_db._get_connection() as conn:
            conn.execute("DELETE FROM vault_entries")
            conn.execute("DELETE FROM sqlite_sequence WHERE name='vault_entries'")
            conn.commit()
        
        # Закрываем все соединения, чтобы очистка точно применилась
        temp_db.close_all()
        
        # Добавляем записи
        id1 = temp_db.add_entry("Site1", "user1", b"pass1")
        id2 = temp_db.add_entry("Site2", "user2", b"pass2")
        id3 = temp_db.add_entry("Site3", "user3", b"pass3")
                
        entries = temp_db.get_all_entries()
        
        assert len(entries) == 3
        
    
    def test_update_entry(self, temp_db):
        """Тест: обновление записи."""
        entry_id = temp_db.add_entry("Old", "user", b"pass")
        
        success = temp_db.update_entry(
            entry_id,
            title="New Title",
            username="newuser",
            encrypted_password=b"newpass",
            url="",
            notes="",
            tags=""
        )
        
        assert success
        
        updated = temp_db.get_entry(entry_id)
        assert updated['title'] == "New Title"
        assert updated['username'] == "newuser"
    
    def test_delete_entry(self, temp_db):
        """Тест: удаление записи."""
        entry_id = temp_db.add_entry("ToDelete", "user", b"pass")
        
        success = temp_db.delete_entry(entry_id)
        assert success
        
        deleted = temp_db.get_entry(entry_id)
        assert deleted is None
    
    def test_search_entries(self, temp_db):
        """Тест: поиск записей."""

        # Очищаем и принудительно закрываем все соединения
        with temp_db._get_connection() as conn:
            conn.execute("DELETE FROM vault_entries")
            conn.execute("DELETE FROM sqlite_sequence WHERE name='vault_entries'")
            conn.commit()
        
        # Закрываем все соединения, чтобы очистка точно применилась
        temp_db.close_all()
        
            # Добавляем записи с уникальными данными
        temp_db.add_entry("Gmail", "gmail_user", b"pass1")
        temp_db.add_entry("GitHub", "github_user", b"pass2")
        temp_db.add_entry("Google", "google_user", b"pass3")
        
        # Поиск по названию
        results = temp_db.search_entries("Gmail")
        assert len(results) == 1
        assert results[0]['title'] == "Gmail"
        
        # Поиск по username
        results = temp_db.search_entries("github")
        assert len(results) == 1
        assert results[0]['username'] == "github_user"
        
        # Поиск по общему слову
        results = temp_db.search_entries("user")
        assert len(results) == 3
    
    def test_settings(self, temp_db):
        """Тест: работа с настройками."""
        # Установка
        temp_db.set_setting("test_key", "test_value")
        
        # Получение
        value = temp_db.get_setting("test_key")
        assert value == "test_value"
        
        # Обновление
        temp_db.set_setting("test_key", "new_value")
        value = temp_db.get_setting("test_key")
        assert value == "new_value"
        
        # Несуществующий ключ
        value = temp_db.get_setting("not_exists", default="default")
        assert value == "default"