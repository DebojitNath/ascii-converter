"""
Terminal ASCII Art Live Drawer & Animator
Animates and draws ASCII art in real-time inside your CMD / PowerShell terminal.
Supports Typewriter, Scanline, and Cyberpunk Matrix Dissolve effects.
"""

import sys
import time
import os
import random
import argparse
import shutil
from pathlib import Path

# Enable Windows ANSI Virtual Terminal processing and UTF-8 encoding
if os.name == "nt":
    os.system("")
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 24-bit TrueColor ANSI Colors
COLORS = {
    "cyan": "\033[38;2;0;240;255m",
    "green": "\033[38;2;0;255;102m",
    "amber": "\033[38;2;255;176;0m",
    "magenta": "\033[38;2;255;0;128m",
    "white": "\033[38;2;255;255;255m",
    "gray": "\033[38;2;100;100;100m",
    "reset": "\033[0m",
    "bright": "\033[1m",
    "dim": "\033[2m",
}

CLEAR_SCREEN = "\033[2J\033[H"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"

# Built-in Default Art: Creation of Adam (Retro PROJECT.EXE)
DEFAULT_ASCII = r"""
                                    .----------------------------------.
                                    | [=] PROJECT.EXE            _ X |
                                    |----------------------------------|
                                    |                                  |
              .---.                 |       ...                        |                     .---.
             /     \                |    .-'   `-.                     |                    /     \
            /  .-.  \               |   /  .-.    \                    |                   /  .-.  \
    _______/  /   \  \____          |  /  /   \    \                   |          ________/  /   \  \_______
   / ===== \ /     \ / === \        | /  /     \    \                  |         / ====== \ /     \ / ====== \
  / /-----\ '       ' /-----\       |/  /       \    `---.             |        / /------\ '       ' /------\ \
 / /       \         /       \      /  /         \        \            |       / /        \         /        \ \
( (         )       (         )    /  /           \        \           |      ( (          )       (          ) )
 \ \_______/         \_______/    /  /             \____    \          |       \ \________/         \________/ /
  \_______/           \_______/  /  /                   \    \         |        \________/           \________/
   |     |             |     |  /  /                     \    \        |         |      |             |      |
   |  A  |             |  D  | (  (                       )    )_______|         |  G   |             |  O   |
   |  D  |             |  A  |  \  \                     /    /        |         |  O   |             |  D   |
   |  A  |             |  M  |   \  \                   /    /         |         |  D   |             |      |
   '-----'             '-----'    \  \                 /    /          |         '------'             '------'
                                   \  '---------------'    /           |
                                    `---------------------'            |
                                    |                                  |
                                    '----------------------------------'
"""

def typewriter_draw(lines: list[str], char_delay: float = 0.0008, line_delay: float = 0.02, color: str = "cyan"):
    """Draws characters one by one with a typewriter effect."""
    c = COLORS.get(color, COLORS["cyan"])
    sys.stdout.write(HIDE_CURSOR + CLEAR_SCREEN)
    sys.stdout.flush()

    for line in lines:
        for char in line:
            sys.stdout.write(f"{c}{char}{COLORS['reset']}")
            sys.stdout.flush()
            if char != " ":
                time.sleep(char_delay)
        sys.stdout.write("\n")
        time.sleep(line_delay)

    sys.stdout.write(SHOW_CURSOR)
    sys.stdout.flush()


def scanline_draw(lines: list[str], speed: float = 0.015, color: str = "green"):
    """Draws line-by-line like a CRT electron beam sweep."""
    c = COLORS.get(color, COLORS["green"])
    sys.stdout.write(HIDE_CURSOR + CLEAR_SCREEN)
    sys.stdout.flush()

    for line in lines:
        sys.stdout.write(f"{c}{COLORS['bright']}{line}{COLORS['reset']}\n")
        sys.stdout.flush()
        time.sleep(speed)

    sys.stdout.write(f"\n{SHOW_CURSOR}")
    sys.stdout.flush()


def matrix_dissolve_draw(lines: list[str], color: str = "cyan", iterations: int = 18):
    """Cyberpunk matrix particle dissolve: characters glitch and lock into place."""
    c = COLORS.get(color, COLORS["cyan"])
    matrix_chars = "0123456789ABCDEF$#@*+=-:. "
    
    height = len(lines)
    width = max(len(line) for line in lines) if lines else 0

    final_grid = [list(line.ljust(width)) for line in lines]
    display_grid = [[" " for _ in range(width)] for _ in range(height)]

    non_empty = [(r, col) for r in range(height) for col in range(len(final_grid[r])) if final_grid[r][col] != ' ']
    total = len(non_empty)

    sys.stdout.write(HIDE_CURSOR + CLEAR_SCREEN)
    sys.stdout.flush()

    revealed = set()
    step_size = max(1, total // iterations) if iterations > 0 else total

    for step in range(iterations):
        remaining = [p for p in non_empty if p not in revealed]
        to_lock = random.sample(remaining, min(step_size, len(remaining)))
        for r, col in to_lock:
            revealed.add((r, col))
            display_grid[r][col] = final_grid[r][col]

        buffer = []
        for r in range(height):
            line_buf = []
            for col in range(width):
                if (r, col) in revealed:
                    line_buf.append(f"{c}{display_grid[r][col]}")
                elif (r, col) in non_empty and random.random() < 0.15:
                    line_buf.append(f"{COLORS['dim']}{random.choice(matrix_chars)}")
                else:
                    line_buf.append(" ")
            buffer.append("".join(line_buf))

        sys.stdout.write("\033[H" + "\n".join(buffer) + COLORS["reset"])
        sys.stdout.flush()
        time.sleep(0.04)

    buffer = ["".join([f"{c}{final_grid[r][col]}" for col in range(width)]) for r in range(height)]
    sys.stdout.write("\033[H" + "\n".join(buffer) + f"{COLORS['reset']}\n\n{SHOW_CURSOR}")
    sys.stdout.flush()


def main():
    term_cols = shutil.get_terminal_size((80, 24)).columns
    # Leave 2 chars margin to avoid auto-wrap on terminals
    auto_width = max(20, term_cols - 2)

    parser = argparse.ArgumentParser(description="Terminal ASCII Art Live Drawer & Animator")
    parser.add_argument("-f", "--file", type=str, default=None, help="Path to text or image file to draw")
    parser.add_argument(
        "-m", "--mode",
        choices=["typewriter", "scanline", "matrix", "static"],
        default="matrix",
        help="Drawing animation style (default: matrix)"
    )
    parser.add_argument(
        "-c", "--color",
        choices=list(COLORS.keys()),
        default="cyan",
        help="Terminal text color (cyan, green, amber, magenta, white, gray)"
    )
    parser.add_argument("-s", "--speed", type=float, default=1.0, help="Speed multiplier (e.g. 2.0 for 2x faster)")
    
    # Image conversion options
    parser.add_argument("-w", "--width", type=int, default=auto_width, help=f"Output width in characters (default: {auto_width} based on terminal)")
    parser.add_argument("-r", "--ramp", choices=["standard", "detailed", "blocks", "retro", "minimal", "binary", "dots"], default="standard", help="Character ramp preset")
    parser.add_argument("--custom-ramp", type=str, default=None, help="Custom character density string")
    parser.add_argument("-i", "--invert", action="store_true", default=True, help="Invert brightness ramp for dark terminals (default: True)")
    parser.add_argument("--no-invert", action="store_false", dest="invert", help="Disable brightness ramp inversion")
    parser.add_argument("--contrast", type=float, default=1.3, help="Contrast adjustment factor (default: 1.3)")
    parser.add_argument("--brightness", type=float, default=1.0, help="Brightness factor (default: 1.0)")
    parser.add_argument("--no-autocontrast", action="store_true", help="Disable automatic contrast normalization")
    parser.add_argument("--sharpen", type=float, default=0.5, help="Sharpening strength (default: 0.5)")
    parser.add_argument("--dither", action="store_true", help="Enable Floyd-Steinberg dithering")
    parser.add_argument("--scale", type=float, default=0.55, help="Aspect ratio compensation factor (default: 0.55)")

    args = parser.parse_args()

    if args.file:
        p = Path(args.file)
        if not p.exists():
            print(f"Error: File '{args.file}' not found.", file=sys.stderr)
            sys.exit(1)

        if p.suffix.lower() in [".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif"]:
            try:
                from ascii_converter import image_to_ascii
                art_text = image_to_ascii(
                    str(p),
                    width=args.width,
                    aspect_ratio_correction=args.scale,
                    ramp_name=args.ramp,
                    custom_ramp=args.custom_ramp,
                    invert=args.invert,
                    contrast=args.contrast,
                    brightness=args.brightness,
                    autocontrast=not args.no_autocontrast,
                    sharpen=args.sharpen,
                    dither=args.dither,
                )
            except Exception as e:
                print(f"Failed to convert image: {e}", file=sys.stderr)
                sys.exit(1)
        else:
            with open(p, "r", encoding="utf-8") as f:
                art_text = f.read()
    else:
        art_text = DEFAULT_ASCII

    lines = art_text.splitlines()

    try:
        if args.mode == "typewriter":
            typewriter_draw(lines, char_delay=0.0008 / args.speed, line_delay=0.02 / args.speed, color=args.color)
        elif args.mode == "scanline":
            scanline_draw(lines, speed=0.015 / args.speed, color=args.color)
        elif args.mode == "matrix":
            matrix_dissolve_draw(lines, color=args.color, iterations=max(1, int(18 / args.speed)))
        elif args.mode == "static":
            c = COLORS.get(args.color, COLORS["cyan"])
            print(f"{c}{art_text}{COLORS['reset']}")
    except KeyboardInterrupt:
        sys.stdout.write(f"{SHOW_CURSOR}\n{COLORS['reset']}\n[Animation stopped]\n")


if __name__ == "__main__":
    main()
