"""
AskMyLaptop AI — Setup Entry Point

Run this script to configure AskMyLaptop for the first time,
or to update an existing configuration.

Usage:
    python setup.py
"""

import sys
import os

# Ensure project root is on sys.path
sys.path.insert(0, os.path.dirname(__file__))

from setup.setup_wizard import SetupWizard


def main() -> None:
    wizard = SetupWizard()
    wizard.run()


if __name__ == "__main__":
    main()
