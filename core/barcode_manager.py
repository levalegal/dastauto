"""
Модуль для работы со штрих-кодами товаров
Генерация, валидация и работа со штрих-кодами
"""
import os
import barcode
from barcode.writer import ImageWriter
from typing import Optional
from PIL import Image
import io


class BarcodeManager:
    """Менеджер для работы со штрих-кодами"""
    
    # Поддерживаемые форматы штрих-кодов
    SUPPORTED_FORMATS = ['ean13', 'ean8', 'code128', 'code39']
    DEFAULT_FORMAT = 'ean13'
    
    def __init__(self, output_dir: str = "barcodes"):
        """
        Инициализация менеджера штрих-кодов
        
        Args:
            output_dir: Директория для сохранения изображений штрих-кодов
        """
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def generate_barcode(self, code: str, barcode_format: str = None) -> Optional[str]:
        """
        Генерация штрих-кода
        
        Args:
            code: Код для генерации штрих-кода
            barcode_format: Формат штрих-кода (ean13, ean8, code128, code39)
            
        Returns:
            Путь к сохраненному изображению штрих-кода или None при ошибке
        """
        if not code:
            return None
        
        barcode_format = barcode_format or self.DEFAULT_FORMAT
        
        if barcode_format not in self.SUPPORTED_FORMATS:
            barcode_format = self.DEFAULT_FORMAT
        
        try:
            # Создание штрих-кода
            if barcode_format == 'ean13':
                barcode_class = barcode.get_barcode_class('ean13')
            elif barcode_format == 'ean8':
                barcode_class = barcode.get_barcode_class('ean8')
            elif barcode_format == 'code128':
                barcode_class = barcode.get_barcode_class('code128')
            elif barcode_format == 'code39':
                barcode_class = barcode.get_barcode_class('code39')
            else:
                barcode_class = barcode.get_barcode_class('ean13')
            
            # Генерация штрих-кода
            barcode_instance = barcode_class(code, writer=ImageWriter())
            
            # Сохранение в файл
            filename = f"{code}_{barcode_format}"
            filepath = os.path.join(self.output_dir, filename)
            barcode_instance.save(filepath)
            
            return f"{filepath}.png"
        except Exception as e:
            print(f"Ошибка при генерации штрих-кода: {e}")
            return None
    
    def generate_barcode_image(self, code: str, barcode_format: str = None) -> Optional[Image.Image]:
        """
        Генерация изображения штрих-кода в памяти
        
        Args:
            code: Код для генерации штрих-кода
            barcode_format: Формат штрих-кода
            
        Returns:
            PIL Image объект или None при ошибке
        """
        if not code:
            return None
        
        barcode_format = barcode_format or self.DEFAULT_FORMAT
        
        if barcode_format not in self.SUPPORTED_FORMATS:
            barcode_format = self.DEFAULT_FORMAT
        
        try:
            # Создание штрих-кода
            if barcode_format == 'ean13':
                barcode_class = barcode.get_barcode_class('ean13')
            elif barcode_format == 'ean8':
                barcode_class = barcode.get_barcode_class('ean8')
            elif barcode_format == 'code128':
                barcode_class = barcode.get_barcode_class('code128')
            elif barcode_format == 'code39':
                barcode_class = barcode.get_barcode_class('code39')
            else:
                barcode_class = barcode.get_barcode_class('ean13')
            
            # Генерация штрих-кода
            barcode_instance = barcode_class(code, writer=ImageWriter())
            
            # Сохранение в буфер
            buffer = io.BytesIO()
            barcode_instance.write(buffer)
            buffer.seek(0)
            
            # Загрузка изображения
            image = Image.open(buffer)
            return image
        except Exception as e:
            print(f"Ошибка при генерации штрих-кода: {e}")
            return None
    
    def validate_barcode(self, code: str, barcode_format: str = None) -> bool:
        """
        Валидация штрих-кода
        
        Args:
            code: Код для валидации
            barcode_format: Формат штрих-кода
            
        Returns:
            True если код валиден, False иначе
        """
        if not code:
            return False
        
        barcode_format = barcode_format or self.DEFAULT_FORMAT
        
        try:
            if barcode_format == 'ean13':
                # EAN13 должен быть 13 цифр
                if len(code) != 13 or not code.isdigit():
                    return False
                # Проверка контрольной суммы
                return self._validate_ean13_checksum(code)
            elif barcode_format == 'ean8':
                # EAN8 должен быть 8 цифр
                if len(code) != 8 or not code.isdigit():
                    return False
                return self._validate_ean8_checksum(code)
            elif barcode_format in ['code128', 'code39']:
                # Code128 и Code39 могут содержать буквы и цифры
                return len(code) > 0
            else:
                return False
        except Exception:
            return False
    
    def _validate_ean13_checksum(self, code: str) -> bool:
        """Валидация контрольной суммы EAN13"""
        try:
            digits = [int(d) for d in code]
            checksum = sum(digits[i] * (1 if i % 2 == 0 else 3) for i in range(12))
            checksum = (10 - (checksum % 10)) % 10
            return checksum == digits[12]
        except Exception:
            return False
    
    def _validate_ean8_checksum(self, code: str) -> bool:
        """Валидация контрольной суммы EAN8"""
        try:
            digits = [int(d) for d in code]
            checksum = sum(digits[i] * (3 if i % 2 == 0 else 1) for i in range(7))
            checksum = (10 - (checksum % 10)) % 10
            return checksum == digits[7]
        except Exception:
            return False
    
    def generate_unique_barcode(self, product_id: int, prefix: str = "200") -> str:
        """
        Генерация уникального штрих-кода для товара
        
        Args:
            product_id: ID товара
            prefix: Префикс для штрих-кода (по умолчанию "200" для внутренних кодов)
            
        Returns:
            Сгенерированный штрих-код
        """
        # Формат: префикс (3 цифры) + ID товара (до 9 цифр) + контрольная сумма (1 цифра)
        # Всего 13 цифр для EAN13
        id_str = str(product_id).zfill(9)
        code_without_checksum = prefix + id_str
        
        # Вычисление контрольной суммы
        digits = [int(d) for d in code_without_checksum]
        checksum = sum(digits[i] * (1 if i % 2 == 0 else 3) for i in range(12))
        checksum = (10 - (checksum % 10)) % 10
        
        return code_without_checksum + str(checksum)

