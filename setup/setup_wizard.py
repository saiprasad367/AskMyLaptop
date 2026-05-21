"""
AskMyLaptop AI — Setup Wizard
Interactive first-time setup that creates config/config.json.

Usage:
    python setup.py
"""

from __future__ import annotations

import os
import sys
import textwrap

# Ensure project root is importable regardless of how setup.py is invoked
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config.config_manager import ConfigManager, ConfigDict
from logs.logger import get_logger

logger = get_logger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def _header() -> None:
    _separator("═")
    print("  AskMyLaptop AI — First-Time Setup Wizard")
    print("  Configure your personal AI assistant")
    _separator("═")
    print()


def _prompt(question: str, default: str = "") -> str:
    """Ask a question; return stripped input (or default if blank)."""
    hint = f" [{default}]" if default else ""
    try:
        answer = input(f"  {question}{hint}: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n\n  Setup cancelled by user.")
        sys.exit(0)
    return answer if answer else default


def _collect_scan_paths() -> list[str]:
    """
    Interactively collect one or more directory paths to scan.
    Validates that each path exists before accepting it.
    """
    print(
        textwrap.dedent("""
        Enter the directories you want AskMyLaptop to scan.
        You can add as many as you like.

        Examples:
          C:/Users/Sai/Documents
          C:/Users/Sai/Desktop
          C:/Users/Sai/Downloads
          C:/Users/Sai/Projects

        Press ENTER with an empty line when you are done.
        """).strip()
    )
    print()

    paths: list[str] = []
    while True:
        raw = _prompt(f"  Path #{len(paths) + 1} (or ENTER to finish)")
        if not raw:
            if not paths:
                print("  [!] You must add at least one path.")
                continue
            break

        # Normalise separators and expand user home (~)
        raw = os.path.expanduser(raw.replace("\\", "/"))

        if not os.path.isdir(raw):
            print(f"  [!] Directory not found: {raw!r}  — please try again.")
            logger.warning("Setup: invalid path entered: %s", raw)
            continue

        paths.append(raw)
        print(f"  [✓] Added: {raw}")
        logger.info("Setup: scan path added: %s", raw)

    return paths


# ─────────────────────────────────────────────────────────────────────────────
# Main wizard logic
# ─────────────────────────────────────────────────────────────────────────────

class SetupWizard:
    """Interactive setup wizard for AskMyLaptop AI."""

    def __init__(self) -> None:
        self.config_manager = ConfigManager()

    def run(self) -> None:
        """Execute the full setup flow."""
        _header()

        # ── Check for existing config ─────────────────────────────────────────
        existing = self.config_manager.load_config()
        if existing:
            print("  [!] An existing configuration was found.")
            overwrite = _prompt("  Overwrite it? (yes/no)", default="no")
            if overwrite.lower() not in ("yes", "y"):
                print("\n  Setup cancelled — existing config kept.\n")
                logger.info("Setup: user chose not to overwrite existing config.")
                return
            print()

        # ── Step 1: Telegram token ─────────────────────────────────────────────
        _separator()
        print("  Step 1 of 3 — Telegram Bot Token")
        _separator()
        print(
            "\n  You need a Telegram bot token from @BotFather.\n"
            "  Instructions: https://core.telegram.org/bots#botfather\n"
        )
        while True:
            token = _prompt("  Telegram Bot Token")
            if token:
                break
            print("  [!] Token cannot be empty.")

        # ── Step 2: Telegram user ID ───────────────────────────────────────────
        print()
        _separator()
        print("  Step 2 of 3 — Your Telegram User ID")
        _separator()
        print(
            "\n  Find your user ID by messaging @userinfobot on Telegram.\n"
            "  It will reply with your numeric ID.\n"
        )
        while True:
            user_id = _prompt("  Your Telegram User ID (numbers only)")
            if user_id and user_id.lstrip("-").isdigit():
                break
            print("  [!] User ID must be a number (e.g. 123456789).")

        # ── Step 3: Scan paths ─────────────────────────────────────────────────
        print()
        _separator()
        print("  Step 3 of 3 — Directories To Scan")
        _separator()
        print()
        scan_paths = _collect_scan_paths()

        # ── Build and save config ──────────────────────────────────────────────
        config: ConfigDict = {
            "telegram_token": token,
            "telegram_user_id": user_id,
            "scan_paths": scan_paths,
        }

        success = self.config_manager.save_config(config)

        print()
        _separator("═")
        if success:
            print("  [✓] Configuration saved successfully!")
            logger.info("Setup: configuration created successfully.")
        else:
            print("  [✗] Failed to save configuration. Check logs/askmylaptop.log")
            logger.error("Setup: failed to save configuration.")
            sys.exit(1)

        # ── Validate immediately ───────────────────────────────────────────────
        if self.config_manager.validate_config(config):
            print("  [✓] Configuration validated.")
        else:
            print("  [!] Validation warnings found — check logs/askmylaptop.log")

        print()
        print("  You are all set! Run:  python main.py  to start AskMyLaptop.")
        _separator("═")
        print()
