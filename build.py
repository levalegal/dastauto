

"""
Скрипт для сборки исполняемого файла приложения Мойдодыр
"""

import os
import sys
import subprocess
import shutil

# Устанавливаем UTF-8 кодировку для вывода
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def check_dependencies():
    """Проверка наличия необходимых зависимостей"""
    try:
        import PyInstaller
        print("[OK] PyInstaller установлен")
    except ImportError:
        print("[!] PyInstaller не установлен. Устанавливаю...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("[OK] PyInstaller установлен")
    
    try:
        import PyQt5
        print("[OK] PyQt5 установлен")
    except ImportError:
        print("[!] PyQt5 не установлен. Устанавливаю...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5"])
        print("[OK] PyQt5 установлен")
    
    try:
        import matplotlib
        print("[OK] matplotlib установлен")
    except ImportError:
        print("[!] matplotlib не установлен. Устанавливаю...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib"])
        print("[OK] matplotlib установлен")

def build_exe():
    """Сборка исполняемого файла"""
    print("\n" + "="*50)
    print("Начинаю сборку исполняемого файла...")
    print("="*50 + "\n")
    

    check_dependencies()
    

    if os.path.exists("build"):
        print("Удаляю папку build...")
        shutil.rmtree("build")
    
    if os.path.exists("dist"):
        print("Удаляю папку dist...")
        shutil.rmtree("dist")
    

    print("\nЗапускаю PyInstaller...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "PyInstaller",
            "build.spec",
            "--clean",
            "--noconfirm"
        ])
        print("\n" + "="*50)
        print("[OK] Сборка завершена успешно!")
        print("="*50)
        print(f"\nИсполняемый файл находится в папке: {os.path.abspath('dist')}")
        print("Имя файла: Moydodyr.exe")
        print("\nПримечание: При первом запуске будет создана база данных moydodyr.db")
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] Ошибка при сборке: {e}")
        sys.exit(1)

if __name__ == "__main__":
    build_exe()

