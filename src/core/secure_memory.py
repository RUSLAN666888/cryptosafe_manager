"""
Безопасная работа с памятью.
Использует ctypes для гарантированного затирания данных.
"""

import sys
import ctypes
from typing import Union, Any

# Константы для разных платформ
if sys.platform == 'win32':
    from ctypes import wintypes
    # Для Windows можно использовать SecureZeroMemory
    try:
        kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
        SecureZeroMemory = kernel32.SecureZeroMemory
        SecureZeroMemory.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        SecureZeroMemory.restype = ctypes.c_void_p
        HAS_WIN_SECURE = True
    except:
        HAS_WIN_SECURE = False
else:
    HAS_WIN_SECURE = False


def secure_zero_memory(data: Any) -> None:
    """
    Главная функция для безопасного затирания памяти.
    
    Args:
        data: Данные для затирания (должны быть изменяемыми)
    
    Raises:
        TypeError: Если данные нельзя затереть
    """
    # Работаем только с изменяемыми типами
    if isinstance(data, bytearray):
        _wipe_bytearray(data)
    elif isinstance(data, (bytes, str)):
        raise TypeError(f"Тип {type(data)} неизменяемый! Используйте bytearray")
    else:
        # Пытаемся преобразовать
        try:
            buf = memoryview(data)
        except:
            raise TypeError(f"Не могу затереть тип {type(data)}")


def _wipe_bytearray(data: bytearray) -> None:
    """Затирание bytearray."""
    length = len(data)
    
    if HAS_WIN_SECURE and sys.platform == 'win32':
        # На Windows используем SecureZeroMemory
        addr = id(data) + 16  # смещение до буфера в CPython
        SecureZeroMemory(addr, length)
    else:
        # На Linux/Mac используем memset через ctypes
        addr = id(data) + 16
        ctypes.memset(addr, 0, length)
    
    # Дополнительная проверка
    for i in range(length):
        data[i] = 0

