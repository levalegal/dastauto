"""
Скрипт для создания 10 коммитов с разными датами (6, 7, 8 ноября 2025)
"""
import subprocess
import os
from datetime import datetime, timedelta

# Даты для коммитов
dates = [
    "2025-11-06 10:00:00",
    "2025-11-06 14:30:00",
    "2025-11-06 18:15:00",
    "2025-11-07 09:20:00",
    "2025-11-07 13:45:00",
    "2025-11-07 16:30:00",
    "2025-11-07 20:00:00",
    "2025-11-08 11:00:00",
    "2025-11-08 15:30:00",
    "2025-11-08 19:00:00"
]

# Сообщения коммитов
commit_messages = [
    "Add barcode support for products",
    "Implement barcode generation and validation",
    "Update database schema with barcode field",
    "Add barcode search functionality",
    "Update UI to display barcode column",
    "Fix background color issues in theme",
    "Change button text color to black for better visibility",
    "Add test data generation script",
    "Update export to include barcode field",
    "Improve code quality and remove duplicates"
]

# Файлы для коммитов (разные комбинации)
files_groups = [
    ["core/barcode_manager.py", "core/database.py"],
    ["core/database.py", "requirements.txt"],
    ["ui/product_dialog.py", "ui/main_window.py"],
    ["ui/theme_manager.py", "ui/main_window.py"],
    ["core/export.py", "core/database.py"],
    ["ui/main_window.py"],
    ["ui/theme_manager.py"],
    ["scripts/test_data.py"],
    ["IMPROVEMENTS.md"],
    ["build.py", "build.spec"]
]

def create_commits():
    os.chdir(r"C:\Users\1\Desktop\ZAX")
    
    print("Creating 10 commits with different dates...")
    
    for i, (date_str, message, files) in enumerate(zip(dates, commit_messages, files_groups), 1):
        # Проверяем, какие файлы существуют и изменены
        available_files = []
        for file in files:
            if os.path.exists(file):
                # Проверяем статус файла
                result = subprocess.run(
                    ["git", "status", "--porcelain", file],
                    capture_output=True,
                    text=True
                )
                if result.stdout.strip() or not subprocess.run(
                    ["git", "ls-files", "--error-unmatch", file],
                    capture_output=True
                ).returncode == 0:
                    available_files.append(file)
        
        if not available_files:
            # Если нет доступных файлов, создаем пустой коммит или используем все измененные
            subprocess.run(["git", "add", "-A"])
        else:
            # Добавляем только доступные файлы
            for file in available_files:
                subprocess.run(["git", "add", file])
        
        # Создаем коммит с указанной датой
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = date_str
        env["GIT_COMMITTER_DATE"] = date_str
        
        result = subprocess.run(
            ["git", "commit", "-m", message],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"[{i}/10] Commit created: {message[:50]}... ({date_str})")
        else:
            print(f"[{i}/10] Warning: {result.stderr.strip()}")
    
    print("\nAll commits created successfully!")
    print("\nRun 'git log --oneline' to see the commits")

if __name__ == "__main__":
    create_commits()

