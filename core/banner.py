"""
Universal Intelligence Core - Dynamic Hacker Banner (fits any screen size)
"""

import shutil
import time
import re

# ANSI color codes
COLORS = {
    "green":        "\033[92m",
    "bright_green": "\033[38;2;0;255;70m",
    "cyan":         "\033[96m",
    "yellow":       "\033[93m",
    "red":          "\033[91m",
    "magenta":      "\033[95m",
    "blue":         "\033[94m",
    "white":        "\033[97m",
    "dark":         "\033[90m",
    "reset":        "\033[0m",
    "bold":         "\033[1m",
    "dim":          "\033[2m",
    "blink":        "\033[5m",
}

def c(color, text):
    return f"{COLORS.get(color,'')}{text}{COLORS['reset']}"

def get_term_width():
    return shutil.get_terminal_size((100, 30)).columns

# ── ASCII logos for UIC — wide / medium / narrow ──────────────────────────────

# "UIC" block letters — wide (>=100 cols)
LOGO_WIDE = [
    r"  ██╗   ██╗███╗   ██╗██╗██╗   ██╗███████╗██████╗ ███████╗ █████╗ ██╗",
    r"  ██║   ██║████╗  ██║██║██║   ██║██╔════╝██╔══██╗██╔════╝██╔══██╗██║",
    r"  ██║   ██║██╔██╗ ██║██║██║   ██║█████╗  ██████╔╝███████╗███████║██║",
    r"  ██║   ██║██║╚██╗██║██║╚██╗ ██╔╝██╔══╝  ██╔══██╗╚════██║██╔══██║██║",
    r"  ╚██████╔╝██║ ╚████║██║ ╚████╔╝ ███████╗██║  ██║███████║██║  ██║███████╗",
    r"   ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═══╝  ╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚══════╝",
    r"",
    r"  ██╗███╗   ██╗████████╗███████╗██╗     ██╗     ██╗ ██████╗ ███████╗███╗   ██╗ ██████╗███████╗",
    r"  ██║████╗  ██║╚══██╔══╝██╔════╝██║     ██║     ██║██╔════╝ ██╔════╝████╗  ██║██╔════╝██╔════╝",
    r"  ██║██╔██╗ ██║   ██║   █████╗  ██║     ██║     ██║██║  ███╗█████╗  ██╔██╗ ██║██║     █████╗  ",
    r"  ██║██║╚██╗██║   ██║   ██╔══╝  ██║     ██║     ██║██║   ██║██╔══╝  ██║╚██╗██║██║     ██╔══╝  ",
    r"  ██║██║ ╚████║   ██║   ███████╗███████╗███████╗██║╚██████╔╝███████╗██║ ╚████║╚██████╗███████╗",
    r"  ╚═╝╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚══════╝╚══════╝╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═══╝ ╚═════╝╚══════╝",
    r"",
    r"  ██████╗ ██████╗ ██████╗ ███████╗",
    r" ██╔════╝██╔═══██╗██╔══██╗██╔════╝",
    r" ██║     ██║   ██║██████╔╝█████╗  ",
    r" ██║     ██║   ██║██╔══██╗██╔══╝  ",
    r" ╚██████╗╚██████╔╝██║  ██║███████╗",
    r"  ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝",
]

# Medium (>=70 cols)
LOGO_MEDIUM = [
    r"  ██╗   ██╗██╗ ██████╗",
    r"  ██║   ██║██║██╔════╝",
    r"  ██║   ██║██║██║     ",
    r"  ██║   ██║██║██║     ",
    r"  ╚██████╔╝██║╚██████╗",
    r"   ╚═════╝ ╚═╝ ╚═════╝",
    r"",
    r"  Universal Intelligence Core",
]

# Narrow (<70 cols)
LOGO_NARROW = [
    r"  ██╗   ██╗██╗ ██████╗",
    r"  ██║   ██║██║██╔════╝",
    r"  ╚██████╔╝██║╚██████╗",
    r"   ╚═════╝ ╚═╝ ╚═════╝",
    r"  UIC",
]


def show_banner():
    width = get_term_width()
    now   = time.strftime("%Y-%m-%d %H:%M:%S")

    # Pick logo based on terminal width
    if width >= 100:
        logo       = LOGO_WIDE
        logo_color = "bright_green"
    elif width >= 70:
        logo       = LOGO_MEDIUM
        logo_color = "bright_green"
    else:
        logo       = LOGO_NARROW
        logo_color = "green"

    border = "─" * (width - 2)

    print(c("dark", "╔" + border + "╗"))

    for line_text in logo:
        padded = line_text.ljust(width - 4)
        print(c("dark", "║ ") + c(logo_color, padded) + c("dark", " ║"))

    print(c("dark", "╠" + border + "╣"))

    # ── Info bar ──────────────────────────────────────────────────────────────
    tag     = "UNIVERSAL INTELLIGENCE CORE"
    version = "v2.0.0"
    status  = c("green", "● ONLINE")

    info_line  = f"  {c('yellow', tag)}  {c('dark', '|')}  {c('cyan', version)}  {c('dark', '|')}  {status}"
    clean_info = re.sub(r'\033\[[0-9;]*m', '', info_line)
    pad        = max(0, width - 4 - len(clean_info))
    print(c("dark", "║ ") + info_line + " " * pad + c("dark", " ║"))

    # ── Status bar ────────────────────────────────────────────────────────────
    time_str = f"  {c('dark', 'TIME:')} {c('green', now)}"
    sys_str  = f"  {c('dark', 'SYS:')} {c('green', 'SECURE')}"
    enc_str  = f"  {c('dark', 'ENC:')} {c('green', 'AES-256')}"
    clean_t  = re.sub(r'\033\[[0-9;]*m', '', time_str + sys_str + enc_str)
    pad2     = max(0, width - 4 - len(clean_t))
    print(c("dark", "║ ") + time_str + sys_str + enc_str + " " * pad2 + c("dark", " ║"))

    print(c("dark", "╚" + "─" * (width - 2) + "╝"))
    print()
