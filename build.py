

"""
Скрипт для сборки исполняемого файла приложения Мойдодыр
"""

import os
import sys
import subprocess
import shutil

def check_dependencies():
    """Проверка наличия необходимых зависимостей"""
    try:
        import PyInstaller
        print("✓ PyInstaller установлен")
    except ImportError:
        print("✗ PyInstaller не установлен. Устанавливаю...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller установлен")
    
    try:
        import PyQt5
        print("✓ PyQt5 установлен")
    except ImportError:
        print("✗ PyQt5 не установлен. Устанавливаю...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5"])
        print("✓ PyQt5 установлен")
    
    try:
        import matplotlib
        print("✓ matplotlib установлен")
    except ImportError:
        print("✗ matplotlib не установлен. Устанавливаю...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "matplotlib"])
        print("✓ matplotlib установлен")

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
        print("✓ Сборка завершена успешно!")
        print("="*50)
        print(f"\nИсполняемый файл находится в папке: {os.path.abspath('dist')}")
        print("Имя файла: Moydodyr.exe")
        print("\nПримечание: При первом запуске будет создана база данных moydodyr.db")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Ошибка при сборке: {e}")
        sys.exit(1)

if __name__ == "__main__":
    build_exe()

