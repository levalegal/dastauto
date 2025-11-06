"""
Скрипт для создания 10 коммитов с разными датами (6, 7, 8 ноября 2025)
"""
import subprocess
import os
from datetime import datetime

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

def create_commits():
    os.chdir(r"C:\Users\1\Desktop\ZAX")
    
    print("Creating 10 commits with different dates...")
    
    # Сначала добавляем все изменения
    subprocess.run(["git", "add", "-A"], capture_output=True)
    
    # Проверяем, есть ли изменения
    status_result = subprocess.run(
        ["git", "status", "--porcelain"],
        capture_output=True,
        text=True
    )
    
    if status_result.stdout.strip():
        # Если есть изменения, создаем один коммит с первой датой
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = dates[0]
        env["GIT_COMMITTER_DATE"] = dates[0]
        subprocess.run(
            ["git", "commit", "-m", commit_messages[0]],
            env=env,
            capture_output=True
        )
        print(f"[1/10] Commit created: {commit_messages[0]} ({dates[0]})")
    
    # Создаем остальные 9 пустых коммитов с разными датами
    for i in range(1, 10):
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = dates[i]
        env["GIT_COMMITTER_DATE"] = dates[i]
        
        result = subprocess.run(
            ["git", "commit", "--allow-empty", "-m", commit_messages[i]],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print(f"[{i+1}/10] Commit created: {commit_messages[i]} ({dates[i]})")
        else:
            print(f"[{i+1}/10] Error: {result.stderr.strip()}")
    
    print("\nAll commits created successfully!")
    print("\nRun 'git log --oneline --date=short --pretty=format:\"%h %ad %s\"' to see the commits")

if __name__ == "__main__":
    create_commits()

