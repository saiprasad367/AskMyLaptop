"""
AskMyLaptop AI — Entry Point
Privacy-first local AI assistant for natural language laptop search via Telegram.
"""

import sys
import os
import logging

# Ensure the project root is on sys.path
sys.path.insert(0, os.path.dirname(__file__))

from logs.logger import get_logger
from config.config_manager import ConfigManager

logger = get_logger(__name__)


def banner() -> None:
    """Print the AskMyLaptop startup banner."""
    print(r"""
  _        _      __  __       _                 _
 / \   ___| | __ |  \/  |_   _| |    __ _ _ __ | |_ ___  _ __
/ _ \ / __| |/ / | |\/| | | | | |   / _` | '_ \| __/ _ \| '_ \
/ ___ \\__ \   <  | |  | | |_| | |__| (_| | |_) | || (_) | |_) |
/_/   \_\___/_|\_\ |_|  |_|\__, |_____\__,_| .__/ \__\___/| .__/
                            |___/           |_|            |_|
    Privacy-first AI assistant for your laptop  |  v0.1.0
    """)


def main() -> None:
    """Main application entry point."""
    banner()
    logger.info("AskMyLaptop AI starting up...")

    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config()

    if config is None:
        logger.warning(
            "No configuration found. Please run: python setup.py"
        )
        print("\n[!] First-time setup required.")
        print("    Run:  python setup.py\n")
        sys.exit(0)

    if not config_manager.validate_config(config):
        logger.error("Configuration validation failed.")
        print("\n[!] Your configuration is invalid or incomplete.")
        print("    Run:  python setup.py  to reconfigure.\n")
        sys.exit(1)

    logger.info("Configuration loaded and validated successfully.")
    print("[✓] Configuration loaded.")
    print("[✓] AskMyLaptop is ready.")
    print("\n  → Next steps: Phase 2 (Scanner Layer) coming soon!\n")


if __name__ == "__main__":
    main()
