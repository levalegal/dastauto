# Инструкция по сборке исполняемого файла

## Быстрый старт

### Windows

Просто запустите `build.bat`:
```bash
build.bat
```

### Linux/Mac

Запустите скрипт сборки:
```bash
python build.py
```

## Требования

- Python 3.7 или выше
- Установленные зависимости из `requirements.txt`

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Сборка вручную

Если нужно собрать вручную:

```bash
pyinstaller build.spec --clean --noconfirm
```

## Результат

После успешной сборки:
- Исполняемый файл: `dist/Moydodyr.exe`
- Размер: ~100-200 МБ (зависит от версий библиотек)
- Тип: Standalone executable (не требует Python на целевой машине)

## Решение проблем

### Ошибка: "PyInstaller не найден"
```bash
pip install pyinstaller
```

### Ошибка: "Не найден модуль PyQt5"
```bash
pip install PyQt5
```

### Ошибка: "Не найден модуль matplotlib"
```bash
pip install matplotlib
```

### Большой размер exe файла

Это нормально для приложений с PyQt5 и matplotlib. Все зависимости включены в один файл.

Для уменьшения размера можно:
1. Использовать `--onefile` режим (уже используется)
2. Исключить неиспользуемые модули в `build.spec`
3. Использовать UPX сжатие (включено по умолчанию)

### Ошибки при запуске exe

1. Проверьте, что все зависимости указаны в `hiddenimports` в `build.spec`
2. Попробуйте собрать с `console=True` в `build.spec` для отладки
3. Проверьте логи ошибок Windows

## Добавление иконки

Чтобы добавить иконку приложения:

1. Создайте файл `icon.ico` (формат ICO для Windows)
2. Обновите `build.spec`:
   ```python
   icon='icon.ico',
   ```

## Дополнительные опции PyInstaller

Для отладки можно использовать:
```bash
pyinstaller build.spec --debug=all
```

Для сборки без UPX сжатия:
```bash
pyinstaller build.spec --noupx
```

