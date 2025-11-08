import json
import os
from typing import Dict, Any


class ConfigManager:
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.default_config = {
            "window_geometry": {
                "width": 1400,
                "height": 800,
                "x": 100,
                "y": 100
            },
            "auto_backup": {
                "enabled": False,
                "interval_days": 7
            },
            "notifications": {
                "low_stock_enabled": True,
                "show_popup": True
            },
            "table": {
                "auto_resize_columns": True,
                "alternate_row_colors": True
            },
            "export": {
                "default_format": "csv",
                "include_deleted": False
            },
            "import": {
                "skip_errors": True,
                "validate_data": True
            },
            "theme": {
                "current": "light"
            }
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    config = self.default_config.copy()
                    config.update(user_config)
                    return config
            except Exception:
                return self.default_config.copy()
        return self.default_config.copy()
    
    def save_config(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass
    
    def get(self, key: str, default=None):
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any):
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save_config()
    
    def reset_to_default(self):
        self.config = self.default_config.copy()
        self.save_config()

