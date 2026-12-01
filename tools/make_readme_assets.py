#!/usr/bin/env python3
"""Compose README hero cover (1672x941) and v1.0 statistics overview (1600x760)."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BASE_COVER = ROOT / "work" / "release_100" / "cover_base.png"
ASSETS_DIR = ROOT / "assets"
OUT_COVER = ASSETS_DIR / "readme-cover-zh-hk.png"
OUT_STATS = ASSETS_DIR / "statistics-v1.0-overview.png"


def _font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for p in candidates:
        fp = Path(p)
        if fp.is_file():
            return ImageFont.truetype(str(fp), size=size)
    raise FileNotFoundError(f"Font not found: {candidates}")


def _draw_shadow_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    shadow: tuple[int, int, int, int] = (0, 0, 0, 185),
    offset: tuple[int, int] = (3, 4),
) -> None:
    x, y = xy
    draw.text((x + offset[0], y + offset[1]), text, font=font, fill=shadow)
    draw.text((x, y), text, font=font, fill=fill)


def build_cover(base_path: Path, out_path: Path) -> None:
    w, h = 1672, 941
    src = Image.open(base_path).convert("RGBA")
    cover = ImageOps.fit(src, (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    # Top subtle vignette + bottom rich dark gradient for crisp typography
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    for y in range(0, 260):
        alpha = int(170 * (1.0 - y / 260.0) ** 1.4)
        od.line([(0, y), (w, y)], fill=(10, 16, 26, alpha))

    grad_start = int(h * 0.56)
    span = h - grad_start
    for y in range(grad_start, h):
        t = (y - grad_start) / max(1, span)
        alpha = int(235 * (t ** 1.25))
        od.line([(0, y), (w, y)], fill=(10, 15, 24, alpha))

    cover = Image.alpha_composite(cover, overlay)
    draw = ImageDraw.Draw(cover)

    gold = (229, 193, 94, 255)
    cream = (247, 244, 235, 255)
    sub_white = (224, 232, 242, 255)

    # Top-center title block
    f_hero = _font([r"C:\Windows\Fonts\arialbd.ttf"], 72)
    hero_txt = "GTA V ENHANCED"
    hb = draw.textbbox((0, 0), hero_txt, font=f_hero)
    hx = (w - (hb[2] - hb[0])) // 2 - hb[0]
    hy = 44 - hb[1]
    _draw_shadow_text(draw, (hx, hy), hero_txt, f_hero, cream, offset=(3, 4))

    f_sub = _font([r"C:\Windows\Fonts\msjhbd.ttc", r"C:\Windows\Fonts\msjh.ttc"], 34)
    sub_txt = "v1.0 全面重譯"
    sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (w - sw) // 2 - sb[0]
    sy = 136 - sb[1]
    _draw_shadow_text(draw, (sx, sy), sub_txt, f_sub, gold, offset=(2, 3))

    line_y = sy + (sb[3] - sb[1]) // 2 + sb[1]
    draw.line([(sx - 180, line_y), (sx - 24, line_y)], fill=gold, width=3)
    draw.line([(sx + sw + 24, line_y), (sx + sw + 180, line_y)], fill=gold, width=3)

    # Bottom-left sister branding (matching ACBlackFlagResynced)
    f_main = _font([r"C:\Windows\Fonts\msjhbd.ttc", r"C:\Windows\Fonts\msjh.ttc"], 96)
    main_txt = "繁體中文・香港"
    _draw_shadow_text(draw, (64, 706), main_txt, f_main, cream, offset=(4, 5))

    f_tag = _font([r"C:\Windows\Fonts\msjhbd.ttc", r"C:\Windows\Fonts\msjh.ttc"], 34)
    tag_txt = "非官方玩家語言包"
    tb = draw.textbbox((0, 0), tag_txt, font=f_tag)
    tw_px = tb[2] - tb[0]
    _draw_shadow_text(draw, (68, 836), tag_txt, f_tag, sub_white, offset=(2, 3))

    # Bottom gold bar + bottom-right author signature
    f_auth = _font([r"C:\Windows\Fonts\msjhbd.ttc", r"C:\Windows\Fonts\msjh.ttc"], 36)
    auth_txt = "柔軟的蝦"
    ab = draw.textbbox((0, 0), auth_txt, font=f_auth)
    aw = ab[2] - ab[0]
    ax = w - 68 - aw - ab[0]
    _draw_shadow_text(draw, (ax, 834), auth_txt, f_auth, cream, offset=(2, 3))

    bar_y = 858
    draw.line([(68 + tw_px + 28, bar_y), (w - 68 - aw - 28, bar_y)], fill=gold, width=4)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cover.convert("RGB").save(out_path, format="PNG", optimize=True)


def build_stats(out_path: Path) -> None:
    w, h = 1600, 760
    img = Image.new("RGBA", (w, h), (15, 22, 34, 255))
    draw = ImageDraw.Draw(img)

    # Subtle outer border
    gold = (226, 185, 75, 255)
    crimson = (201, 59, 59, 255)
    teal = (62, 168, 176, 255)
    slate_card = (24, 34, 50, 255)
    slate_border = (52, 70, 96, 255)
    white = (242, 246, 252, 255)
    muted = (168, 182, 202, 255)

    draw.rounded_rectangle([18, 18, w - 18, h - 18], radius=24, outline=slate_border, width=2)

    f_title = _font([r"C:\Windows\Fonts\msjhbd.ttc"], 38)
    f_h2 = _font([r"C:\Windows\Fonts\msjhbd.ttc"], 26)
    f_body = _font([r"C:\Windows\Fonts\msjhbd.ttc"], 21)
    f_small = _font([r"C:\Windows\Fonts\msjh.ttc", r"C:\Windows\Fonts\msjhbd.ttc"], 19)
    f_num = _font([r"C:\Windows\Fonts\arialbd.ttf"], 34)

    draw.text((54, 42), "GTA V Enhanced 繁中香港化 v1.0 — 全庫重譯與質檢統計", font=f_title, fill=white)
    draw.text((54, 94), "Grand Theft Auto V Enhanced (1.0.1158.16)  ·  三階段全面重譯  ·  1,547 檔 / 706,980 條全庫通過 7-Gate QA", font=f_small, fill=gold)

    # Left Card: Corpus Breakdown
    lx1, ly1, lx2, ly2 = 54, 152, 774, 622
    draw.rounded_rectangle([lx1, ly1, lx2, ly2], radius=18, fill=slate_card, outline=slate_border, width=2)
    draw.text((lx1 + 30, ly1 + 26), "全庫語料規模與覆寫總覽", font=f_h2, fill=white)

    # KPI pills inside Left Card
    kpis = [
        ("1,547", "GXT2 檔案", gold),
        ("706,980", "總條目數", white),
        ("300,427", "實機異動條目", crimson),
    ]
    kx = lx1 + 30
    for val, lbl, col in kpis:
        draw.rounded_rectangle([kx, ly1 + 80, kx + 206, ly1 + 178], radius=12, fill=(17, 25, 38, 255), outline=(44, 60, 84, 255), width=1)
        draw.text((kx + 18, ly1 + 94), val, font=f_num, fill=col)
        draw.text((kx + 18, ly1 + 140), lbl, font=f_small, fill=muted)
        kx += 224

    # Stacked bar 1: CJK vs Non-CJK
    draw.text((lx1 + 30, ly1 + 210), "條目結構分佈（非 CJK 元數據 100% 原樣鎖定）", font=f_body, fill=white)
    bx, by, bw, bh = lx1 + 30, ly1 + 250, 660, 36
    cjk_w = int(bw * (376867 / 706980))
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(58, 76, 102, 255))
    draw.rounded_rectangle([bx, by, bx + cjk_w, by + bh], radius=8, fill=gold)
    draw.text((bx, by + 46), "CJK 中文條目：376,867 (53.3%)          非 CJK 鎖定：330,113 (46.7%)", font=f_small, fill=muted)

    # Stacked bar 2: Overrides impact
    draw.text((lx1 + 30, ly1 + 332), "v1.0 全面重譯複合鍵覆寫命中", font=f_body, fill=white)
    by2 = ly1 + 372
    ov_w = int(bw * (277199 / 376867))
    draw.rounded_rectangle([bx, by2, bx + bw, by2 + bh], radius=8, fill=(58, 76, 102, 255))
    draw.rounded_rectangle([bx, by2, bx + ov_w, by2 + bh], radius=8, fill=crimson)
    draw.text((bx, by2 + 46), "v1.0 覆寫命中位置：277,199 處（佔全部 CJK 73.6%）  ·  171,107 唯一條目", font=f_small, fill=muted)

    # Right Card: 3-Phase Breakdown
    rx1, ry1, rx2, ry2 = 810, 152, 1546, 622
    draw.rounded_rectangle([rx1, ry1, rx2, ry2], radius=18, fill=slate_card, outline=slate_border, width=2)
    draw.text((rx1 + 30, ry1 + 26), "三階段重譯進度（全數 100% 完成）", font=f_h2, fill=white)

    phases = [
        ("Phase 1 · Core 3 故事對白", "1,695 / 1,695 批 · 重譯 59,274 / 61,310 對", 59274 / 61310, gold),
        ("Phase 2 · Core 3 UI／系統", "1,615 / 1,615 批 · 重譯 52,548 / 86,301 對", 52548 / 86301, teal),
        ("Phase 3 · DLC 獨有全部文本", "1,394 / 1,394 批 · 重譯 60,223 / 75,087 對", 60223 / 75087, crimson),
    ]
    py = ry1 + 90
    bar_w = 670
    for title_p, desc_p, ratio, col in phases:
        draw.text((rx1 + 30, py), title_p, font=f_body, fill=white)
        draw.text((rx1 + 30, py + 30), desc_p, font=f_small, fill=muted)
        pby = py + 62
        draw.rounded_rectangle([rx1 + 30, pby, rx1 + 30 + bar_w, pby + 24], radius=7, fill=(40, 54, 74, 255))
        draw.rounded_rectangle([rx1 + 30, pby, rx1 + 30 + int(bar_w * ratio), pby + 24], radius=7, fill=col)
        pct = f"{ratio * 100:.1f}% 重譯"
        draw.text((rx1 + 575, py + 2), pct, font=f_small, fill=col)
        py += 118

    # Bottom Quality Strip
    draw.rounded_rectangle([54, 650, w - 54, 718], radius=14, fill=(20, 36, 30, 255), outline=(66, 166, 114, 255), width=2)
    draw.text(
        (82, 670),
        "[PASS] 7-Gate 全庫 QA 0 錯誤   ·   MHeiHK-Bold (13,485 碼位) 0 缺字   ·   含 5,315 條英中錯譯修正   ·   Core 3 RPF 1,215 檔零錯回讀",
        font=f_body,
        fill=(152, 236, 188, 255),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="PNG", optimize=True)


def main() -> int:
    if not BASE_COVER.is_file():
        raise FileNotFoundError(f"Missing base cover artwork: {BASE_COVER}")
    build_cover(BASE_COVER, OUT_COVER)
    build_stats(OUT_STATS)
    print(f"Generated {OUT_COVER} ({OUT_COVER.stat().st_size} bytes)")
    print(f"Generated {OUT_STATS} ({OUT_STATS.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
