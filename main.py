"""
╔══════════════════════════════════════════════════════════╗
║            Universal Intelligence Core                  ║
║                      v2.0.0                             ║
╚══════════════════════════════════════════════════════════╝
"""

import sys
import os
import time
import shutil
import threading

from core.banner import show_banner
from core.security import SecurityManager
from core.connector import UniversalConnector
from core.discovery import SchemaDiscovery
from core.intelligence import IntelligenceEngine
from utils.display import (
    hacker_print, print_menu, print_success,
    print_error, print_warning, print_info, prompt, clear_screen
)


def boot_sequence():
    """Animated boot sequence."""
    clear_screen()
    show_banner()

    steps = [
        ("Initializing Universal Intelligence Core",    0.4),
        ("Loading security protocols",                   0.3),
        ("Activating schema discovery engine",           0.3),
        ("Establishing encryption layer",                0.3),
        ("Starting universal DB connector",              0.3),
        ("Running integrity checks",                     0.2),
        ("System ready",                                 0.2),
    ]

    for msg, delay in steps:
        hacker_print(f"  [ BOOT ] {msg}...", color="cyan", animate=True)
        time.sleep(delay)

    print()
    hacker_print("  ✔  ALL SYSTEMS OPERATIONAL", color="green", bold=True)
    print()
    time.sleep(0.5)


def connect_menu():
    """Database connection setup."""
    clear_screen()
    show_banner()
    hacker_print("\n  ── DATABASE CONNECTION ──────────────────────────────", color="yellow")
    print()
    print("  Select database type:")
    print()
    options = [
        ("1", "MongoDB",    "mongodb://localhost:27017/"),
        ("2", "PostgreSQL", "postgresql://user:pass@localhost:5432/dbname"),
        ("3", "MySQL",      "mysql://user:pass@localhost:3306/dbname"),
        ("4", "SQLite",     "sqlite:///path/to/database.db"),
        ("5", "Custom URI", ""),
    ]
    for num, name, example in options:
        hacker_print(f"    [{num}]  {name:<15}", color="green", newline=False)
        if example:
            hacker_print(f"  e.g. {example}", color="dark", newline=False)
        print()

    print()
    choice = prompt("Select DB type", required=True)
    db_map = {"1": "mongodb", "2": "postgresql", "3": "mysql", "4": "sqlite", "5": "custom"}
    db_type = db_map.get(choice, "custom")

    if choice == "4":
        path = prompt("SQLite file path", required=True)
        uri = f"sqlite:///{path}"
    elif choice == "5":
        uri = prompt("Enter full connection URI", required=True)
        db_type = uri.split("://")[0] if "://" in uri else "unknown"
    else:
        uri = prompt("Connection URI", required=True)

    db_name = prompt("Database name (leave blank to auto-detect)")

    return db_type, uri, db_name or None


def main():
    boot_sequence()

    # ── Security Login ─────────────────────────────────────
    sec = SecurityManager()
    if not sec.authenticate():
        print_error("ACCESS DENIED. Terminating session.")
        sys.exit(1)

    hacker_print("\n  ✔  AUTHENTICATION SUCCESSFUL", color="green", bold=True)
    time.sleep(0.5)

    # ── DB Connection ──────────────────────────────────────
    while True:
        try:
            db_type, uri, db_name = connect_menu()
            hacker_print(f"\n  [ CONN ] Connecting to {db_type.upper()}...", color="cyan", animate=True)
            time.sleep(0.5)

            connector = UniversalConnector(db_type, uri, db_name)
            connector.connect()
            hacker_print("  ✔  CONNECTION ESTABLISHED", color="green", bold=True)
            break
        except Exception as e:
            print_error(f"Connection failed: {e}")
            retry = prompt("Retry? (yes/no)", default="yes")
            if retry.lower() != "yes":
                sys.exit(1)

    # ── Schema Discovery ────────────────────────────────────
    hacker_print("\n  [ SCAN ] Running schema discovery...", color="cyan", animate=True)
    time.sleep(0.4)
    discovery = SchemaDiscovery(connector)
    schema = discovery.discover()

    # ── Intelligence Engine ─────────────────────────────────
    engine = IntelligenceEngine(connector, discovery, sec)

    hacker_print(f"  ✔  DISCOVERED {len(schema)} COLLECTIONS/TABLES", color="green", bold=True)
    time.sleep(0.3)

    # ── Main Loop ───────────────────────────────────────────
    while True:
        clear_screen()
        show_banner()
        engine.main_menu()


if __name__ == "__main__":
    main()
