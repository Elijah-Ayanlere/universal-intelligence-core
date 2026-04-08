"""
Universal Intelligence Core - Hacker-style Terminal Display Utilities
"""

import sys
import os
import time
import shutil
import re

# ── ANSI Colors ───────────────────────────────────────────────────────────────
COLORS = {
    "green":         "\033[92m",
    "bright_green":  "\033[38;2;0;255;70m",
    "cyan":          "\033[96m",
    "yellow":        "\033[93m",
    "red":           "\033[91m",
    "magenta":       "\033[95m",
    "blue":          "\033[94m",
    "white":         "\033[97m",
    "dark":          "\033[90m",
    "reset":         "\033[0m",
    "bold":          "\033[1m",
    "dim":           "\033[2m",
    "underline":     "\033[4m",
}

def c(color: str, text: str) -> str:
    return f"{COLORS.get(color, '')}{text}{COLORS['reset']}"

def strip_ansi(text: str) -> str:
    return re.sub(r'\033\[[0-9;]*m', '', text)

def get_width() -> int:
    return shutil.get_terminal_size((100, 30)).columns

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

# ── Core print functions ──────────────────────────────────────────────────────
def hacker_print(text: str, color: str = "green", bold: bool = False,
                 animate: bool = False, newline: bool = True):
    styled = c(color, text)
    if bold:
        styled = f"{COLORS['bold']}{styled}"
    if animate:
        for ch in styled:
            sys.stdout.write(ch)
            sys.stdout.flush()
            time.sleep(0.008)
        if newline:
            print()
    else:
        if newline:
            print(styled)
        else:
            sys.stdout.write(styled)
            sys.stdout.flush()

def print_success(msg: str):
    print(f"\n  {c('green', '✔')}  {c('green', msg)}")

def print_error(msg: str):
    print(f"\n  {c('red', '✘')}  {c('red', msg)}")

def print_warning(msg: str):
    print(f"\n  {c('yellow', '⚠')}  {c('yellow', msg)}")

def print_info(msg: str):
    print(f"\n  {c('cyan', 'ℹ')}  {c('cyan', msg)}")

def print_menu(items: list):
    for key, label in items:
        print(f"  {c('green', f'[{key}]')}  {label}")

def prompt(label: str, required: bool = False, default: str = None) -> str:
    hint  = f" {c('dark', f'[{default}]')}" if default else ""
    req   = c("red", " *") if required else ""
    arrow = c("green", "▶")
    val   = input(f"  {arrow} {label}{req}{hint}: ").strip()
    if not val and default:
        return default
    if required and not val:
        print_error(f"{label} is required.")
        return prompt(label, required, default)
    return val or None

# ── Table / Record display ────────────────────────────────────────────────────
def print_records(records: list, collection: str, max_cols: int = 6):
    """Print records as a compact hacker-style table."""
    if not records:
        hacker_print("  (No records)", color="dark")
        return

    width = get_width()

    # Pick display columns (first max_cols meaningful ones)
    skip  = {"password", "hash", "salt"}
    all_keys = []
    for r in records:
        for k in r.keys():
            if k not in all_keys and k.lower() not in skip:
                all_keys.append(k)

    cols = all_keys[:max_cols]
    col_w = max(8, (width - 4) // max(len(cols), 1) - 2)
    col_w = min(col_w, 30)

    # Header
    header = "  " + "  ".join(c("yellow", str(col)[:col_w].ljust(col_w)) for col in cols)
    print(header)
    print(f"  {c('dark', '─' * (width - 4))}")

    for rec in records:
        row_parts = []
        for col in cols:
            val = str(rec.get(col, ""))[:col_w].ljust(col_w)
            # Color code by content
            if col in ("status", "type"):
                if "active" in val.lower() or "income" in val.lower():
                    val = c("green", val)
                elif "inactive" in val.lower() or "expense" in val.lower():
                    val = c("red", val)
                else:
                    val = c("yellow", val)
            elif col in ("_id", "id"):
                val = c("dark", val)
            elif col in ("amount", "salary", "budget"):
                val = c("cyan", val)
            else:
                val = c("white", val)
            row_parts.append(val)
        print("  " + "  ".join(row_parts))

    print()

def print_record_detail(record: dict, collection: str):
    """Print a single record with full detail."""
    width = get_width()
    print()
    hacker_print(f"  ╔══ RECORD DETAIL — {collection.upper()} ══", color="yellow")
    print(f"  {c('dark', '─' * (width - 4))}")
    skip = {"password", "hash", "salt"}
    for k, v in record.items():
        if k.lower() in skip:
            v = c("dark", "*** HIDDEN ***")
        key_str = c("cyan",  f"  {str(k):<25}")
        val_str = c("white", str(v)[:width - 30])
        print(f"{key_str}  {val_str}")
    print(f"  {c('dark', '─' * (width - 4))}")
    print()
