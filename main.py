"""
CryptoSafe Manager
Главный файл для запуска приложения
"""

import sys  
from pathlib import Path  

# Добавляем путь к проекту
sys.path.insert(0, str(Path(__file__).parent))

from src.gui.main_window import MainWindow


def main():
    app = MainWindow()
    app.run()
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)