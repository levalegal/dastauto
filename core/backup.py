import sqlite3
import shutil
import os
from datetime import datetime, timedelta
from typing import Optional
import threading
import time


class BackupManager:
    def __init__(self, db_name: str = "moydodyr.db", config_manager=None):
        self.db_name = db_name
        self.backup_dir = "backups"
        self.config_manager = config_manager
        self._backup_timer = None
        self._backup_thread = None
        self._stop_backup = False
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
    
    def create_backup(self, custom_name: Optional[str] = None) -> str:
        if not os.path.exists(self.db_name):
            raise FileNotFoundError(f"База данных {self.db_name} не найдена")
        
        if custom_name:
            backup_name = custom_name
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"moydodyr_backup_{timestamp}.db"
        
        backup_path = os.path.join(self.backup_dir, backup_name)
        shutil.copy2(self.db_name, backup_path)
        return backup_path
    
    def restore_backup(self, backup_path: str):
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"Резервная копия {backup_path} не найдена")
        
        if os.path.exists(self.db_name):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            old_backup = f"{self.db_name}.old_{timestamp}"
            shutil.copy2(self.db_name, old_backup)
        
        shutil.copy2(backup_path, self.db_name)
    
    def list_backups(self) -> list:
        if not os.path.exists(self.backup_dir):
            return []
        
        backups = []
        for file in os.listdir(self.backup_dir):
            if file.endswith('.db'):
                file_path = os.path.join(self.backup_dir, file)
                file_stat = os.stat(file_path)
                backups.append({
                    'name': file,
                    'path': file_path,
                    'size': file_stat.st_size,
                    'created': datetime.fromtimestamp(file_stat.st_mtime)
                })
        
        backups.sort(key=lambda x: x['created'], reverse=True)
        return backups
    
    def delete_backup(self, backup_path: str):
        if os.path.exists(backup_path):
            os.remove(backup_path)
    
    def start_auto_backup(self):
        """Запуск автоматического резервного копирования"""
        if self._backup_thread and self._backup_thread.is_alive():
            return
        
        self._stop_backup = False
        self._backup_thread = threading.Thread(target=self._auto_backup_loop, daemon=True)
        self._backup_thread.start()
    
    def stop_auto_backup(self):
        """Остановка автоматического резервного копирования"""
        self._stop_backup = True
        if self._backup_thread:
            self._backup_thread.join(timeout=5)
    
    def _auto_backup_loop(self):
        """Цикл автоматического резервного копирования"""
        last_backup_date = None
        
        while not self._stop_backup:
            try:
                if not self.config_manager:
                    time.sleep(3600)
                    continue
                
                auto_backup_enabled = self.config_manager.get('auto_backup.enabled', False)
                if not auto_backup_enabled:
                    time.sleep(3600)
                    continue
                
                interval_days = self.config_manager.get('auto_backup.interval_days', 7)
                

                now = datetime.now()
                if last_backup_date is None:

                    backups = self.list_backups()
                    if backups:
                        last_backup_date = backups[0]['created']
                    else:
                        last_backup_date = now - timedelta(days=interval_days + 1)
                

                days_since_backup = (now - last_backup_date).days
                if days_since_backup >= interval_days:
                    try:
                        self.create_backup()
                        last_backup_date = now

                        self.cleanup_old_backups(keep_count=10)
                    except Exception as e:
                        print(f"Ошибка при автоматическом создании бэкапа: {e}")
                

                time.sleep(3600)
                
            except Exception as e:
                print(f"Ошибка в цикле автоматического бэкапа: {e}")
                time.sleep(3600)
    
    def cleanup_old_backups(self, keep_count: int = 10):
        """Очистка старых резервных копий, оставляет только последние N"""
        backups = self.list_backups()
        if len(backups) > keep_count:

            backups_to_delete = backups[keep_count:]
            for backup in backups_to_delete:
                try:
                    self.delete_backup(backup['path'])
                except Exception as e:
                    print(f"Ошибка при удалении старого бэкапа {backup['name']}: {e}")
    
    def get_backup_info(self) -> dict:
        """Получение информации о настройках резервного копирования"""
        backups = self.list_backups()
        total_size = sum(b['size'] for b in backups)
        
        return {
            'total_backups': len(backups),
            'total_size': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'latest_backup': backups[0]['created'] if backups else None,
            'auto_backup_enabled': self.config_manager.get('auto_backup.enabled', False) if self.config_manager else False,
            'auto_backup_interval': self.config_manager.get('auto_backup.interval_days', 7) if self.config_manager else 7
        }

