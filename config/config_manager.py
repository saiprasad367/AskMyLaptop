"""
AskMyLaptop AI — Config Manager
Handles loading, saving, and validating config/config.json.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

from logs.logger import get_logger

logger = get_logger(__name__)

# ── Default paths ─────────────────────────────────────────────────────────────
_CONFIG_DIR = os.path.join(os.path.dirname(__file__))
CONFIG_PATH = os.path.join(_CONFIG_DIR, "config.json")

# ── Canonical config structure ────────────────────────────────────────────────
ConfigDict = Dict[str, Any]

_DEFAULT_CONFIG: ConfigDict = {
    "telegram_token": "",
    "telegram_user_id": "",
    "scan_paths": [],
}


class ConfigManager:
    """
    Manages persistent configuration stored in config/config.json.

    Usage:
        mgr = ConfigManager()
        config = mgr.load_config()
        mgr.save_config(config)
        mgr.validate_config(config)
    """

    def __init__(self, config_path: str = CONFIG_PATH) -> None:
        self.config_path = config_path

    # ─────────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────────

    def load_config(self) -> Optional[ConfigDict]:
        """
        Load configuration from disk.

        Returns:
            A dict with config values, or None if the file doesn't exist.
        """
        if not os.path.isfile(self.config_path):
            logger.debug("Config file not found at: %s", self.config_path)
            return None

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config: ConfigDict = json.load(f)
            logger.info("Configuration loaded from: %s", self.config_path)
            return config
        except json.JSONDecodeError as exc:
            logger.error("Config file is not valid JSON: %s", exc)
            return None
        except OSError as exc:
            logger.error("Could not read config file: %s", exc)
            return None

    def save_config(self, config: ConfigDict) -> bool:
        """
        Persist configuration to disk.

        Args:
            config: Dictionary of configuration values.

        Returns:
            True on success, False on failure.
        """
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            logger.info("Configuration saved to: %s", self.config_path)
            return True
        except OSError as exc:
            logger.error("Could not write config file: %s", exc)
            return False

    def validate_config(self, config: Optional[ConfigDict]) -> bool:
        """
        Validate that all required fields are present and non-empty.

        Checks:
            - telegram_token is non-empty
            - telegram_user_id is non-empty
            - scan_paths is a non-empty list of existing directories

        Args:
            config: Configuration dict to validate.

        Returns:
            True if valid, False otherwise.
        """
        if config is None:
            logger.warning("Validation failed: config is None")
            return False

        errors: list[str] = []

        # ── Token ─────────────────────────────────────────────────────────────
        token = config.get("telegram_token", "").strip()
        if not token:
            errors.append("telegram_token is missing or empty")

        # ── User ID ───────────────────────────────────────────────────────────
        user_id = str(config.get("telegram_user_id", "")).strip()
        if not user_id:
            errors.append("telegram_user_id is missing or empty")

        # ── Scan paths ────────────────────────────────────────────────────────
        scan_paths = config.get("scan_paths", [])
        if not isinstance(scan_paths, list) or len(scan_paths) == 0:
            errors.append("scan_paths is missing or empty")
        else:
            for path in scan_paths:
                if not os.path.isdir(path):
                    errors.append(f"scan_path does not exist: {path!r}")

        # ── Report ────────────────────────────────────────────────────────────
        if errors:
            for err in errors:
                logger.warning("Validation error: %s", err)
            return False

        logger.info("Configuration validated successfully.")
        return True

    def get_default_config(self) -> ConfigDict:
        """Return a copy of the default (empty) config structure."""
        return dict(_DEFAULT_CONFIG)
