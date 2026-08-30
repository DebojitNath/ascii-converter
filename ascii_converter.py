"""
ASCII Art Generator
Converts any image (especially 1-bit pixel art, dithered art, and photos) into customizable ASCII Art.
"""

import argparse
import sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps, ImageFilter

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Preset Character Density Ramps (from darkest/densest to lightest, or vice versa)
RAMPS = {
    "standard": "@%#*+=-:. ",
    "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,\"^`'. ",
    "blocks": "█▓▒░ ",
    "retro": "MWNXK0Okxdolc:;,'.. ",
    "minimal": "#+-. ",
    "binary": "10 ",
    "dots": "⣿⣶⣤⣀ ",
}

def image_to_ascii(
    image_path: str,
    width: int = 120,
    aspect_ratio_correction: float = 0.55,
    ramp_name: str = "standard",
    custom_ramp: str = None,
    invert: bool = False,
    contrast: float = 1.0,
    brightness: float = 1.0,
    autocontrast: bool = True,
    sharpen: float = 0.0,
    dither: bool = False,
) -> str:
    """
    Convert an image file to an ASCII string.

    :param image_path: Path to the image file
    :param width: Number of character columns in the output
    :param aspect_ratio_correction: Monospace font height/width compensation factor (typically 0.5 - 0.55)
    :param ramp_name: Name of preset ramp to use
    :param custom_ramp: Custom string of characters sorted by density
    :param invert: Invert brightness (e.g. for light-on-dark vs dark-on-light terminals)
    :param contrast: Contrast enhancement multiplier (1.0 = unchanged)
    :param brightness: Brightness multiplier (1.0 = unchanged)
    :param autocontrast: Automatically normalize dynamic range and stretch contrast
    :param sharpen: Sharpening strength (0.0 = none, 1.0+ = sharpened edges)
    :param dither: Enable Floyd-Steinberg dithering for smooth gradients
    :return: Formatted multiline ASCII art string
    """
    ramp = custom_ramp if custom_ramp else RAMPS.get(ramp_name, RAMPS["standard"])
    if invert:
        ramp = ramp[::-1]

    # Open image
    img = Image.open(image_path)

    # Handle alpha channel / transparency
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        bg_color = (0, 0, 0) if invert else (255, 255, 255)
        bg = Image.new("RGB", img.size, bg_color)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        bg.paste(img, mask=img.split()[3])
        img = bg
    else:
        img = img.convert("RGB")

    # Convert to grayscale
    img_gray = img.convert("L")

    # Apply auto-contrast normalization to restore full dynamic range
    if autocontrast:
        try:
            img_gray = ImageOps.autocontrast(img_gray, cutoff=1)
        except Exception:
            pass

    # Apply contrast adjustments
    if contrast != 1.0:
        enhancer = ImageEnhance.Contrast(img_gray)
        img_gray = enhancer.enhance(contrast)

    # Apply brightness adjustments
    if brightness != 1.0:
        enhancer = ImageEnhance.Brightness(img_gray)
        img_gray = enhancer.enhance(brightness)

    # Apply sharpening if requested
    if sharpen > 0:
        enhancer = ImageEnhance.Sharpness(img_gray)
        img_gray = enhancer.enhance(1.0 + sharpen)

    # Calculate new height preserving aspect ratio with character font correction
    orig_w, orig_h = img_gray.size
    aspect_ratio = orig_h / orig_w
    height = int(width * aspect_ratio * aspect_ratio_correction)
    height = max(1, height)

    # Resize image to target ASCII dimensions
    resized_img = img_gray.resize((width, height), Image.Resampling.LANCZOS)

    num_chars = len(ramp)

    if dither:
        # Floyd-Steinberg dithering mapped to character levels
        quantized = resized_img.quantize(colors=num_chars, dither=Image.Dither.FLOYDSTEINBERG)
        pixels = list(quantized.getdata())
        ascii_chars = [ramp[min(p, num_chars - 1)] for p in pixels]
    else:
        # Direct grayscale mapping
        get_data_fn = getattr(resized_img, "get_flattened_data", resized_img.getdata)
        pixels = list(get_data_fn())
        ascii_chars = [ramp[min(int(p / 256 * num_chars), num_chars - 1)] for p in pixels]

    # Chunk into lines
    lines = [
        "".join(ascii_chars[i * width : (i + 1) * width])
        for i in range(height)
    ]
    return "\n".join(lines)


def export_html(ascii_art: str, output_path: str, title: str = "ASCII Art", theme: str = "cyber_green"):
    """
    Exports the ASCII art to a standalone styled HTML file with CRT/retro aesthetic.
    """
    themes = {
        "cyber_green": {"bg": "#0a0d0a", "fg": "#00ff66", "glow": "rgba(0, 255, 102, 0.4)"},
        "amber_crt": {"bg": "#0d0a05", "fg": "#ffb000", "glow": "rgba(255, 176, 0, 0.4)"},
        "cyber_cyan": {"bg": "#060b13", "fg": "#00f0ff", "glow": "rgba(0, 240, 255, 0.4)"},
        "pure_white": {"bg": "#000000", "fg": "#ffffff", "glow": "rgba(255, 255, 255, 0.2)"},
        "light_mode": {"bg": "#ffffff", "fg": "#111111", "glow": "transparent"},
    }
    t = themes.get(theme, themes["cyber_green"])

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            background-color: {t['bg']};
            color: {t['fg']};
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 2rem;
            font-family: "Courier New", Courier, monospace;
            overflow: auto;
        }}
        pre {{
            font-size: 8px;
            line-height: 8px;
            letter-spacing: 0px;
            text-shadow: 0 0 6px {t['glow']};
            user-select: all;
            white-space: pre;
            background: rgba(0, 0, 0, 0.4);
            padding: 24px;
            border-radius: 8px;
            border: 1px solid rgba(255,255,255,0.08);
            box-shadow: 0 8px 32px rgba(0,0,0,0.5);
        }}
    </style>
</head>
<body>
    <pre>{ascii_art}</pre>
</body>
</html>"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)


def main():
    parser = argparse.ArgumentParser(description="Convert an image to ASCII art")
    parser.add_argument("image", help="Path to input image file")
    parser.add_argument("-w", "--width", type=int, default=120, help="Output width in characters (default: 120)")
    parser.add_argument("-r", "--ramp", choices=list(RAMPS.keys()), default="standard", help="Character density preset")
    parser.add_argument("--custom-ramp", type=str, default=None, help="Custom character density string")
    parser.add_argument("-i", "--invert", action="store_true", help="Invert character ramp (for dark backgrounds)")
    parser.add_argument("-c", "--contrast", type=float, default=1.0, help="Contrast adjustment factor (e.g. 1.5)")
    parser.add_argument("-b", "--brightness", type=float, default=1.0, help="Brightness factor (e.g. 1.2)")
    parser.add_argument("--no-autocontrast", action="store_true", help="Disable automatic contrast normalization")
    parser.add_argument("--sharpen", type=float, default=0.0, help="Sharpening strength (e.g. 1.0 or 2.0)")
    parser.add_argument("--dither", action="store_true", help="Enable Floyd-Steinberg dithering")
    parser.add_argument("-o", "--output", type=str, default=None, help="Save ASCII output to a .txt file")
    parser.add_argument("--html", type=str, default=None, help="Export to styled HTML file")
    parser.add_argument("--theme", choices=["cyber_green", "amber_crt", "cyber_cyan", "pure_white", "light_mode"], default="cyber_green")

    args = parser.parse_args()

    input_path = Path(args.image)
    if not input_path.exists():
        print(f"Error: File '{args.image}' not found.", file=sys.stderr)
        sys.exit(1)

    result = image_to_ascii(
        str(input_path),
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

    # Print to stdout
    print(result)

    # Save to file if requested
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"\n[Saved text output to {args.output}]")

    # Export to HTML if requested
    if args.html:
        export_html(result, args.html, title=f"ASCII - {input_path.name}", theme=args.theme)
        print(f"[Saved HTML output to {args.html}]")


if __name__ == "__main__":
    main()
