"""
AskMyLaptop AI — Config Manager
Handles loading, saving, and validating configuration.

Secret separation strategy:
  .env              → TELEGRAM_TOKEN, TELEGRAM_USER_ID   (never committed)
  config/config.json → scan_paths only                   (non-sensitive)

load_config() merges both sources and returns a single unified dict.
save_config() writes scan_paths to config.json and secrets to .env.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

from logs.logger import get_logger

logger = get_logger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
_PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))   # repo root
ENV_PATH      = os.path.join(_PROJECT_ROOT, ".env")
CONFIG_PATH   = os.path.join(os.path.dirname(__file__), "config.json")

ConfigDict = Dict[str, Any]


class ConfigManager:
    """
    Manages persistent configuration for AskMyLaptop AI.

    Sources:
        .env              — TELEGRAM_TOKEN, TELEGRAM_USER_ID
        config/config.json — scan_paths

    Usage:
        mgr    = ConfigManager()
        config = mgr.load_config()   # unified dict
        mgr.save_config(config)      # writes both files
        mgr.validate_config(config)  # checks all required fields
    """

    def __init__(
        self,
        env_path: str = ENV_PATH,
        config_path: str = CONFIG_PATH,
    ) -> None:
        self.env_path    = env_path
        self.config_path = config_path

    # ─────────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────────

    def load_config(self) -> Optional[ConfigDict]:
        """
        Load and merge configuration from .env and config.json.

        Returns:
            Unified config dict, or None if neither source exists yet.
        """
        env_values  = self._load_env()
        json_values = self._load_json()

        # If nothing exists at all → first-time setup required
        if env_values is None and json_values is None:
            logger.debug("No .env or config.json found — first-time setup needed.")
            return None

        config: ConfigDict = {}

        # Secrets from .env
        config["telegram_token"]   = (env_values or {}).get("telegram_token", "")
        config["telegram_user_id"] = (env_values or {}).get("telegram_user_id", "")

        # Non-sensitive settings from config.json
        config["scan_paths"] = (json_values or {}).get("scan_paths", [])

        logger.info("Configuration loaded (env=%s, json=%s)",
                    "OK" if env_values else "missing",
                    "OK" if json_values else "missing")
        return config

    def save_config(self, config: ConfigDict) -> bool:
        """
        Persist configuration:
          - Secrets (token, user_id) → .env
          - scan_paths → config/config.json

        Args:
            config: Unified configuration dict.

        Returns:
            True if both writes succeeded.
        """
        env_ok  = self._save_env(config)
        json_ok = self._save_json(config)
        return env_ok and json_ok

    def validate_config(self, config: Optional[ConfigDict]) -> bool:
        """
        Check all required fields are present and valid.

        Validates:
            - telegram_token is non-empty
            - telegram_user_id is non-empty and numeric
            - scan_paths is a non-empty list of existing directories

        Returns:
            True if valid, False otherwise.
        """
        if config is None:
            logger.warning("Validation failed: config is None")
            return False

        errors: list[str] = []

        token = config.get("telegram_token", "").strip()
        if not token:
            errors.append("TELEGRAM_TOKEN is missing in .env")

        user_id = str(config.get("telegram_user_id", "")).strip()
        if not user_id:
            errors.append("TELEGRAM_USER_ID is missing in .env")
        elif not user_id.lstrip("-").isdigit():
            errors.append(f"TELEGRAM_USER_ID must be numeric, got: {user_id!r}")

        scan_paths = config.get("scan_paths", [])
        if not isinstance(scan_paths, list) or len(scan_paths) == 0:
            errors.append("scan_paths is missing or empty in config/config.json")
        else:
            for path in scan_paths:
                if not os.path.isdir(path):
                    errors.append(f"scan_path does not exist: {path!r}")

        if errors:
            for err in errors:
                logger.warning("Validation error: %s", err)
            return False

        logger.info("Configuration validated successfully.")
        return True

    def get_default_config(self) -> ConfigDict:
        """Return a blank config skeleton."""
        return {"telegram_token": "", "telegram_user_id": "", "scan_paths": []}

    # ─────────────────────────────────────────────────────────────────────────
    # Private helpers — .env
    # ─────────────────────────────────────────────────────────────────────────

    def _load_env(self) -> Optional[dict[str, str]]:
        """
        Parse the .env file manually (key=value lines).
        Also honours actual OS environment variables so Docker / CI works.
        Falls back to python-dotenv if available for richer .env support.
        """
        # Try python-dotenv first (richer .env support)
        try:
            from dotenv import dotenv_values
            values = dotenv_values(self.env_path)  # does NOT pollute os.environ
        except ImportError:
            values = self._parse_env_file(self.env_path)

        # Layer: OS env vars override file values (useful in CI/Docker)
        token   = os.environ.get("TELEGRAM_TOKEN")   or values.get("TELEGRAM_TOKEN", "")
        user_id = os.environ.get("TELEGRAM_USER_ID") or values.get("TELEGRAM_USER_ID", "")

        if not token and not user_id and not os.path.isfile(self.env_path):
            return None

        return {
            "telegram_token":   token.strip(),
            "telegram_user_id": user_id.strip(),
        }

    def _parse_env_file(self, path: str) -> dict[str, str]:
        """Minimal .env parser (no python-dotenv dependency)."""
        result: dict[str, str] = {}
        if not os.path.isfile(path):
            return result
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        key, _, val = line.partition("=")
                        result[key.strip()] = val.strip().strip('"').strip("'")
        except OSError as exc:
            logger.warning("Cannot read .env file: %s", exc)
        return result

    def _save_env(self, config: ConfigDict) -> bool:
        """Write TELEGRAM_TOKEN and TELEGRAM_USER_ID to .env."""
        token   = str(config.get("telegram_token", "")).strip()
        user_id = str(config.get("telegram_user_id", "")).strip()

        content = (
            "# AskMyLaptop AI — Secrets\n"
            "# This file is git-ignored. Never commit it.\n\n"
            f"TELEGRAM_TOKEN={token}\n"
            f"TELEGRAM_USER_ID={user_id}\n"
        )
        try:
            with open(self.env_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info("Secrets written to: %s", self.env_path)
            return True
        except OSError as exc:
            logger.error("Could not write .env: %s", exc)
            return False

    # ─────────────────────────────────────────────────────────────────────────
    # Private helpers — config.json
    # ─────────────────────────────────────────────────────────────────────────

    def _load_json(self) -> Optional[dict[str, Any]]:
        if not os.path.isfile(self.config_path):
            return None
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.debug("config.json loaded from: %s", self.config_path)
            # Strip any secrets that may have been written by older versions
            data.pop("telegram_token", None)
            data.pop("telegram_user_id", None)
            return data
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Cannot read config.json: %s", exc)
            return None

    def _save_json(self, config: ConfigDict) -> bool:
        """Write scan_paths (and only scan_paths) to config.json."""
        payload = {"scan_paths": config.get("scan_paths", [])}
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
            logger.info("config.json saved to: %s", self.config_path)
            return True
        except OSError as exc:
            logger.error("Could not write config.json: %s", exc)
            return False
