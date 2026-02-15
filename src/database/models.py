"""
Модели базы данных - описание таблиц
"""

# SQL для создания таблиц
SCHEMA = """
-- Таблица с паролями
CREATE TABLE IF NOT EXISTS vault_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    username TEXT NOT NULL,
    encrypted_password BLOB NOT NULL,
    url TEXT,
    notes TEXT,
    tags TEXT,  -- JSON строка с тегами
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для быстрого поиска
CREATE INDEX IF NOT EXISTS idx_vault_title ON vault_entries(title);
CREATE INDEX IF NOT EXISTS idx_vault_username ON vault_entries(username);

-- Таблица для журнала действий
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    entry_id INTEGER,
    details TEXT,
    signature BLOB,
    FOREIGN KEY (entry_id) REFERENCES vault_entries(id)
);

-- Таблица настроек
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key TEXT UNIQUE NOT NULL,
    setting_value TEXT,
    encrypted BOOLEAN DEFAULT 0
);

-- Таблица для ключей
CREATE TABLE IF NOT EXISTS key_store (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key_type TEXT NOT NULL,
    salt BLOB NOT NULL,
    hash BLOB,
    params TEXT
);

-- Версия базы данных (для будущих обновлений)
PRAGMA user_version = 1;
"""

# Пример данных для тестирования
SAMPLE_DATA = """
-- Добавляем тестовую запись
INSERT INTO vault_entries (title, username, encrypted_password, url, notes, tags)
VALUES (
    'GitHub Test',
    'test_user',
    X'010203040506',  -- заглушка, потом заменим на реальное шифрование
    'https://github.com',
    'Тестовая запись',
    '["тест", "github"]'
);

-- Добавляем настройки
INSERT INTO settings (setting_key, setting_value) VALUES
    ('clipboard_timeout', '30'),
    ('theme', 'default');
"""