import yaml
import os

class Config:
    def __init__(self, config_path="smart_cam/config/settings.yaml"):
        self.config = self._load_config(config_path)

    def _load_config(self, path):
        if not os.path.exists(path):
            # Fallback for running from different directories
            path = os.path.join(os.path.dirname(__file__), "settings.yaml")
        
        try:
            with open(path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}

    def get(self, key, default=None):
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

# Singleton instance
config_loader = Config()
