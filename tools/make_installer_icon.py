#!/usr/bin/env python3
"""Generate copyright-safe multi-resolution Windows installer icon (installer/app.ico)."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ICO_PATH = ROOT / "installer" / "app.ico"
PREVIEW_PATH = ROOT / "work" / "release_100" / "app_icon_preview.png"

SIZES = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        p = Path(path)
        if p.is_file():
            return ImageFont.truetype(str(p), size=size)
    raise FileNotFoundError(f"None of the expected fonts found: {candidates}")


def render_master_icon(size: int = 512) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Vertical navy gradient inside rounded squircle
    pad = 16
    radius = 104
    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, fill=255)

    grad = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad_draw = ImageDraw.Draw(grad)
    top_rgb = (20, 32, 48)
    bot_rgb = (31, 52, 77)
    span = max(1, size - 2 * pad)
    for y in range(pad, size - pad):
        t = (y - pad) / span
        r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * t)
        grad_draw.line([(pad, y), (size - pad, y)], fill=(r, g, b, 255))

    img.paste(grad, (0, 0), mask)
    draw = ImageDraw.Draw(img)

    # Metallic gold outer & inner frame
    gold = (226, 185, 75, 255)
    gold_soft = (182, 144, 52, 200)
    draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=radius, outline=gold, width=14)
    draw.rounded_rectangle([pad + 20, pad + 20, size - pad - 20, size - pad - 20], radius=radius - 18, outline=gold_soft, width=4)

    # Crimson Hong Kong accent strip near bottom
    crimson = (201, 59, 59, 255)
    draw.rounded_rectangle([72, 434, size - 72, 452], radius=9, fill=crimson)

    # Center-upper bold '港' with subtle drop shadow
    cjk_font = _load_font(
        [r"C:\Windows\Fonts\msjhbd.ttc", r"C:\Windows\Fonts\msjh.ttc"],
        size=250,
    )
    glyph = "港"
    bbox = draw.textbbox((0, 0), glyph, font=cjk_font)
    gw = bbox[2] - bbox[0]
    gh = bbox[3] - bbox[1]
    gx = (size - gw) // 2 - bbox[0]
    gy = 54 - bbox[1] + (250 - gh) // 2

    draw.text((gx + 6, gy + 8), glyph, font=cjk_font, fill=(8, 13, 20, 190))
    draw.text((gx, gy), glyph, font=cjk_font, fill=(246, 249, 252, 255))

    # Bottom dark-navy & gold pill: 'HK · 1.0'
    pill_box = [108, 344, size - 108, 414]
    draw.rounded_rectangle(pill_box, radius=24, fill=(14, 22, 34, 240), outline=gold, width=4)

    label_font = _load_font([r"C:\Windows\Fonts\arialbd.ttf"], size=44)
    label = "HK · 1.0"
    lb = draw.textbbox((0, 0), label, font=label_font)
    lw = lb[2] - lb[0]
    lh = lb[3] - lb[1]
    lx = (size - lw) // 2 - lb[0]
    ly = pill_box[1] + ((pill_box[3] - pill_box[1]) - lh) // 2 - lb[1]
    draw.text((lx, ly), label, font=label_font, fill=gold)

    return img


def main() -> int:
    master = render_master_icon(512)
    ICO_PATH.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)

    master.save(ICO_PATH, format="ICO", sizes=SIZES)
    preview = master.resize((256, 256), Image.Resampling.LANCZOS)
    preview.save(PREVIEW_PATH, format="PNG")
    print(f"Generated {ICO_PATH} ({ICO_PATH.stat().st_size} bytes) and {PREVIEW_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
