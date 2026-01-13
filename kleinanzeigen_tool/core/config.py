"""Configuration management for Kleinanzeigen automation tool."""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from dotenv import load_dotenv


class Config:
    """Configuration manager for the application."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration.

        Args:
            config_path: Path to config.yaml file. If None, looks in current directory.
        """
        # Load environment variables
        load_dotenv()

        # Set default config path
        if config_path is None:
            config_path = "config.yaml"

        self.config_path = Path(config_path)
        self.config_data = {}

        # Load config file if exists
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config_data = yaml.safe_load(f) or {}

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key.

        Args:
            key: Configuration key (e.g., 'search.keywords')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config_data

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value if value is not None else default

    @property
    def search_keywords(self) -> List[str]:
        """Get search keywords."""
        return self.get('search.keywords', [])

    @property
    def max_price(self) -> Optional[int]:
        """Get maximum price filter."""
        return self.get('search.max_price')

    @property
    def min_price(self) -> Optional[int]:
        """Get minimum price filter."""
        return self.get('search.min_price')

    @property
    def location(self) -> Optional[str]:
        """Get location filter."""
        return self.get('search.location')

    @property
    def radius_km(self) -> int:
        """Get radius in kilometers."""
        return self.get('search.radius_km', 50)

    @property
    def auto_message(self) -> bool:
        """Check if auto-messaging is enabled."""
        return self.get('messaging.auto_message', False)

    @property
    def message_template(self) -> str:
        """Get message template."""
        return self.get('messaging.template', 'Hallo! Ist {titel} noch verfügbar?')

    @property
    def max_messages_per_hour(self) -> int:
        """Get maximum messages per hour."""
        return self.get('messaging.max_per_hour', 5)

    @property
    def min_days_old(self) -> int:
        """Get minimum days old filter."""
        return self.get('filters.min_days_old', 0)

    @property
    def max_days_old(self) -> int:
        """Get maximum days old filter."""
        return self.get('filters.max_days_old', 3)

    @property
    def exclude_keywords(self) -> List[str]:
        """Get exclude keywords."""
        return self.get('filters.exclude_keywords', [])

    @property
    def kleinanzeigen_email(self) -> Optional[str]:
        """Get email from environment."""
        return os.getenv('KLEINANZEIGEN_EMAIL')

    @property
    def kleinanzeigen_password(self) -> Optional[str]:
        """Get password from environment."""
        return os.getenv('KLEINANZEIGEN_PASSWORD')

    @property
    def headless(self) -> bool:
        """Check if browser should run headless."""
        return os.getenv('HEADLESS', 'true').lower() == 'true'

    @property
    def database_path(self) -> str:
        """Get database path."""
        return os.getenv('DATABASE_PATH', 'kleinanzeigen.db')

    @property
    def anthropic_api_key(self) -> Optional[str]:
        """Get Anthropic API key from environment."""
        return os.getenv('ANTHROPIC_API_KEY')

    @property
    def use_ai_messages(self) -> bool:
        """Check if AI message generation is enabled."""
        return self.get('messaging.use_ai', True)

    @property
    def ai_message_style(self) -> str:
        """Get AI message style."""
        return self.get('messaging.ai_style', 'friendly')

    @property
    def ai_message_intent(self) -> str:
        """Get AI message intent."""
        return self.get('messaging.ai_intent', 'interest')

    @property
    def ai_model(self) -> str:
        """Get AI model to use."""
        return self.get('messaging.ai_model', 'claude-3-5-sonnet-20241022')

    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return self.config_data.copy()
