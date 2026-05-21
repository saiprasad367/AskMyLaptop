"""
AskMyLaptop AI — Centralised Logging
Provides a consistent logger factory for all modules.
"""

import logging
import os
import sys
from datetime import datetime

# ── Attempt to use colorlog for pretty console output ────────────────────────
try:
    import colorlog
    _COLORLOG_AVAILABLE = True
except ImportError:
    _COLORLOG_AVAILABLE = False

# ── Paths ─────────────────────────────────────────────────────────────────────
_LOG_DIR = os.path.join(os.path.dirname(__file__))
_LOG_FILE = os.path.join(_LOG_DIR, "askmylaptop.log")

# ── Module-level flag: have we already set up the root logger? ────────────────
_configured = False


def _configure_root_logger() -> None:
    """Configure the root logger once (file + console handlers)."""
    global _configured
    if _configured:
        return

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    # ── File handler (DEBUG+, plain text) ─────────────────────────────────────
    os.makedirs(_LOG_DIR, exist_ok=True)
    file_handler = logging.FileHandler(_LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)
    root.addHandler(file_handler)

    # ── Console handler (INFO+, coloured if colorlog available) ───────────────
    if _COLORLOG_AVAILABLE:
        console_handler = colorlog.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        color_fmt = colorlog.ColoredFormatter(
            fmt="%(log_color)s%(levelname)-8s%(reset)s | %(cyan)s%(name)s%(reset)s | %(message)s",
            log_colors={
                "DEBUG":    "white",
                "INFO":     "green",
                "WARNING":  "yellow",
                "ERROR":    "red",
                "CRITICAL": "bold_red",
            },
        )
        console_handler.setFormatter(color_fmt)
    else:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        plain_fmt = logging.Formatter(
            fmt="%(levelname)-8s | %(name)s | %(message)s"
        )
        console_handler.setFormatter(plain_fmt)

    root.addHandler(console_handler)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a named logger for a module.

    Usage:
        from logs.logger import get_logger
        logger = get_logger(__name__)
        logger.info("Hello from my module")
    """
    _configure_root_logger()
    return logging.getLogger(name)
