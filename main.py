"""
AskMyLaptop AI — Entry Point
Privacy-first local AI assistant for natural language laptop search via Telegram.
"""

from __future__ import annotations

import sys
import os
import argparse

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
    Privacy-first AI assistant for your laptop  |  v0.2.0
    """)


def _run_scan() -> None:
    """Run a full file-system scan and print a summary."""
    from scanner.scanner_service import ScannerService

    print("\n[→] Starting file system scan …\n")
    service = ScannerService()
    result = service.scan_all()

    print("\n── Scan Complete ──────────────────────────────────")
    print(f"   Files discovered : {result.total_discovered:,}")
    print(f"   Newly indexed    : {result.inserted:,}")
    print(f"   Updated          : {result.updated:,}")
    print(f"   Errors           : {result.errors:,}")
    print(f"   Time elapsed     : {result.elapsed_seconds:.2f}s")

    summary = service.get_summary()
    print(f"\n── Index Summary ──────────────────────────────────")
    print(f"   Total in DB      : {summary['total_files']:,} files")
    total_mb = summary["total_size_bytes"] / (1024 * 1024)
    print(f"   Total size       : {total_mb:.1f} MB")
    print(f"\n   Top file types:")
    for row in summary["by_extension"][:10]:
        print(f"     {row['extension'] or '(none)':12s}  {row['count']:>6,} files")
    print()


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="askmylaptop",
        description="AskMyLaptop AI — privacy-first local file search assistant",
    )
    sub = p.add_subparsers(dest="command")

    sub.add_parser("scan", help="Scan configured directories and index files")
    sub.add_parser("summary", help="Print index summary (no scan)")

    find_p = sub.add_parser("find", help="Find files by name")
    find_p.add_argument("name", help="Filename to search for (partial match)")

    ext_p = sub.add_parser("ext", help="List indexed files by extension")
    ext_p.add_argument("extension", help="Extension to filter by (e.g. .pdf)")

    return p


def main() -> None:
    """Main application entry point."""
    banner()
    logger.info("AskMyLaptop AI starting up…")

    parser = _build_parser()
    args = parser.parse_args()

    # ── Validate configuration ─────────────────────────────────────────────────
    config_manager = ConfigManager()
    config = config_manager.load_config()

    if config is None:
        logger.warning("No configuration found. Run: python setup.py")
        print("\n[!] First-time setup required.")
        print("    Run:  python setup.py\n")
        sys.exit(0)

    if not config_manager.validate_config(config):
        logger.error("Configuration validation failed.")
        print("\n[!] Configuration is invalid. Run: python setup.py\n")
        sys.exit(1)

    logger.info("Configuration loaded and validated.")
    print("[OK] Configuration loaded.")

    # ── Dispatch commands ─────────────────────────────────────────────────────
    if args.command == "scan":
        _run_scan()

    elif args.command == "summary":
        from scanner.scanner_service import ScannerService
        summary = ScannerService().get_summary()
        print(f"\n── Index Summary ──────────────────────────────────")
        print(f"   Total files  : {summary['total_files']:,}")
        total_mb = summary["total_size_bytes"] / (1024 * 1024)
        print(f"   Total size   : {total_mb:.1f} MB")
        print(f"\n   By extension:")
        for row in summary["by_extension"]:
            print(f"     {row['extension'] or '(none)':12s}  {row['count']:>6,} files")
        print()

    elif args.command == "find":
        from scanner.scanner_service import ScannerService
        results = ScannerService().find_file(args.name)
        if not results:
            print(f"\n  No files found matching: {args.name!r}\n")
        else:
            print(f"\n  Found {len(results)} file(s) matching {args.name!r}:\n")
            for r in results:
                size_kb = r["size_bytes"] / 1024
                print(f"  [{r['extension']}]  {r['absolute_path']}  ({size_kb:.1f} KB)")
            print()

    elif args.command == "ext":
        from scanner.scanner_service import ScannerService
        results = ScannerService().find_by_extension(args.extension)
        if not results:
            print(f"\n  No files found with extension: {args.extension!r}\n")
        else:
            print(f"\n  {len(results)} file(s) with extension {args.extension!r}:\n")
            for r in results:
                print(f"  {r['absolute_path']}")
            print()

    else:
        print("[✓] AskMyLaptop is ready.")
        print("\n  Available commands:")
        print("    python main.py scan            — index all configured directories")
        print("    python main.py summary         — show index statistics")
        print('    python main.py find <name>     — search for a file by name')
        print('    python main.py ext  <.ext>     — list files by extension')
        print()


if __name__ == "__main__":
    main()
