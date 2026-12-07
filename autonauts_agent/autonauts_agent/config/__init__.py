"""Configuration loader for Autonauts Agent."""
import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    _instance: Optional['Config'] = None
    _data: Dict[str, Any] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._data:
            self.load()

    def load(self, path: str = "config/config.yaml") -> None:
        """Load configuration from YAML file."""
        config_path = Path(path)
        if not config_path.is_absolute():
            # Try relative to this file's directory
            module_dir = Path(__file__).parent.parent
            config_path = module_dir / path
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        with open(config_path, 'r') as f:
            self._data = yaml.safe_load(f)

    def get(self, key: str, default: Any = None) -> Any:
        """Get config value by dot-notation key (e.g., 'capture.target_fps')."""
        keys = key.split('.')
        value = self._data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value

    def __getitem__(self, key: str) -> Any:
        return self.get(key)

    def __contains__(self, key: str) -> bool:
        return self.get(key) is not None


config = Config()