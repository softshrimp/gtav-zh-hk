#!/usr/bin/env python3
"""Package GTA V zh-HK v0.1.0 deliverables (.oiv, portable .zip, SHA256SUMS.txt)."""

from __future__ import annotations

import hashlib
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT / "dist"
GXT2_OUT = DIST_DIR / "gtav-zhhk-v0.1.0-gxt2"
OXT_OUT = DIST_DIR / "gtav-zhhk-v0.1.0-oxt"
TOOLS_DIR = ROOT / "tools"

OIV_PATH = DIST_DIR / "GTAV-zhHK-v0.1.0.oiv"
PORTABLE_ZIP_PATH = DIST_DIR / "GTAV-zhHK-v0.1.0-portable.zip"
SHA_PATH = DIST_DIR / "SHA256SUMS.txt"

PACKAGE_UUID = "{A7E4C910-5B2E-4D8A-9C3F-8E1A7D6B0101}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def make_icon_png(width: int = 128, height: int = 128) -> bytes:
    """Create a clean 128x128 RGBA PNG icon without external dependencies."""
    def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)

    bg = (24, 34, 47, 255)
    frame = (212, 175, 55, 255)
    accent = (232, 238, 245, 255)
    red_accent = (198, 62, 62, 255)

    # 5x7 bitmap glyphs for 'H', 'K', 'V' to draw crisp geometric monogram
    glyphs = {
        "H": [
            "10001",
            "10001",
            "10001",
            "11111",
            "10001",
            "10001",
            "10001",
        ],
        "K": [
            "10001",
            "10010",
            "10100",
            "11000",
            "10100",
            "10010",
            "10001",
        ],
        "V": [
            "10001",
            "10001",
            "10001",
            "10001",
            "01010",
            "01010",
            "00100",
        ],
    }

    pixels = bytearray(width * height * 4)

    def set_px(x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        if 0 <= x < width and 0 <= y < height:
            off = (y * width + x) * 4
            pixels[off : off + 4] = bytes(rgba)

    for y in range(height):
        for x in range(width):
            set_px(x, y, bg)
            if 6 <= x < width - 6 and 6 <= y < height - 6:
                if x < 10 or x >= width - 10 or y < 10 or y >= height - 10:
                    set_px(x, y, frame)
            if 102 <= y < 108 and 18 <= x < width - 18:
                set_px(x, y, red_accent)

    def draw_glyph(ch: str, ox: int, oy: int, scale: int, color: tuple[int, int, int, int]) -> None:
        grid = glyphs[ch]
        for gy, row in enumerate(grid):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(ox + gx * scale + dx, oy + gy * scale + dy, color)

    draw_glyph("H", 22, 28, 6, accent)
    draw_glyph("K", 62, 28, 6, accent)
    draw_glyph("V", 49, 76, 4, frame)

    raw_rows = bytearray()
    stride = width * 4
    for y in range(height):
        raw_rows.append(0)  # filter type 0
        raw_rows.extend(pixels[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", idat)
        + png_chunk(b"IEND", b"")
    )


def build_assembly_xml(gxt2_names: list[str]) -> str:
    add_lines_update2 = "\n".join(
        f'        <add source="gxt2\\{name}">{name}</add>' for name in gxt2_names
    )
    add_lines_x64b = "\n".join(
        f'        <add source="gxt2\\{name}">{name}</add>' for name in gxt2_names
    )

    description = (
        "GTA V 繁體中文（香港書面語）語言包 v0.1.0（作者：柔軟的蝦）\n"
        "以官方繁體中文為基底，對照官方英文與簡體中文校訂：\n"
        "- 採用地道香港書面語及港式正字，清除台灣／內地詞彙\n"
        "- 人名、綽號、地方名、街區及組織轉為香港粵語譯音\n"
        "- 刪除整個句段最尾句號，保留句中及換行前句號\n"
        "- 100% 保留控制碼、µ 微空格及非文字音頻 metadata\n\n"
        "【重要警示】僅限單機故事模式（Story Mode）使用，切勿在啟用任何模組的情況下進入 GTA Online。"
    )
    large_desc = (
        "收錄全部 609 個遊戲文字檔案（global.gxt2 及 608 個故事模式任務／對白／新聞／選單檔），"
        "共 264,065 條紀錄。\n\n"
        "請選擇安裝至「mods」資料夾（切勿直接覆蓋遊戲原始檔）。"
    )
    licence_text = (
        "原創工具程式碼與本地化修訂由「柔軟的蝦」保留所有權利；"
        "上游工具與參考資料依其 MIT 授權致謝（lollolong/gxt2、Katock-Cricket/GTAV-CNDub-Agent、OpenIV-PackageFormat）。"
        "本套件為非官方玩家語言包，不含任何遊戲本體檔案。"
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package version="2.2" id="{PACKAGE_UUID}" target="Five">
  <metadata>
    <name>GTA V 繁體中文（香港書面語）語言包</name>
    <version>
      <major>0</major>
      <minor>1</minor>
      <tag>v0.1.0 zh-HK</tag>
    </version>
    <author>
      <displayName>柔軟的蝦</displayName>
    </author>
    <description><![CDATA[{description}]]></description>
    <largeDescription displayName="語言規範與安裝提醒"><![CDATA[{large_desc}]]></largeDescription>
    <licence><![CDATA[{licence_text}]]></licence>
  </metadata>
  <colors>
    <headerBackground useBlackTextColor="False">$FF18222F</headerBackground>
    <iconBackground>$FF2A3B52</iconBackground>
  </colors>
  <content>
    <archive path="update\\update2.rpf" createIfNotExist="False" type="RPF7">
      <archive path="x64\\data\\lang\\chinese_rel.rpf" createIfNotExist="False" type="RPF7">
{add_lines_update2}
      </archive>
    </archive>
    <archive path="x64b.rpf" createIfNotExist="False" type="RPF7">
      <archive path="data\\lang\\chinese_rel.rpf" createIfNotExist="False" type="RPF7">
{add_lines_x64b}
      </archive>
    </archive>
  </content>
</package>
"""


def verify_oiv(oiv_path: Path) -> None:
    with zipfile.ZipFile(oiv_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupt ZIP member in {oiv_path}: {bad}")
        names = set(zf.namelist())
        if "assembly.xml" not in names or "icon.png" not in names:
            raise RuntimeError("Missing assembly.xml or icon.png in OIV archive")

        png = zf.read("icon.png")
        if png[:8] != b"\x89PNG\r\n\x1a\n" or png[12:16] != b"IHDR":
            raise RuntimeError("Invalid icon.png header")
        w, h = struct.unpack(">II", png[16:24])
        if (w, h) != (128, 128):
            raise RuntimeError(f"icon.png dimensions {w}x{h} != 128x128")

        xml_bytes = zf.read("assembly.xml")
        root = ET.fromstring(xml_bytes)
        if root.attrib.get("version") != "2.2" or root.attrib.get("target") != "Five":
            raise RuntimeError(f"Unexpected OIV package attributes: {root.attrib}")

        add_nodes = root.findall(".//add")
        if len(add_nodes) != 609 * 2:
            raise RuntimeError(f"Expected 1218 <add> nodes, found {len(add_nodes)}")
        for node in add_nodes:
            src = node.attrib["source"].replace("\\", "/")
            zip_member = f"content/{src}"
            if zip_member not in names:
                raise RuntimeError(f"OIV <add source={src!r}> missing {zip_member} in archive")


def main() -> int:
    gxt2_files = sorted(GXT2_OUT.glob("*.gxt2"))
    oxt_files = sorted(OXT_OUT.glob("*.oxt"))
    if len(gxt2_files) != 609 or len(oxt_files) != 609:
        raise RuntimeError(f"Expected 609 gxt2 & 609 oxt files, got {len(gxt2_files)} / {len(oxt_files)}")

    gxt2_names = [p.name for p in gxt2_files]
    assembly_xml = build_assembly_xml(gxt2_names)
    icon_png = make_icon_png(128, 128)

    with zipfile.ZipFile(OIV_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("assembly.xml", assembly_xml.encode("utf-8"))
        zf.writestr("icon.png", icon_png)
        for p in gxt2_files:
            zf.write(p, f"content/gxt2/{p.name}")

    verify_oiv(OIV_PATH)
    print(f"Built & verified OIV package: {OIV_PATH} ({OIV_PATH.stat().st_size} bytes)")

    # Build portable ZIP
    doc_names = ["README.md", "COMPATIBILITY.md", "VALIDATION.md", "RIGHTS.md", "CHANGELOG.md"]
    with zipfile.ZipFile(PORTABLE_ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in gxt2_files:
            zf.write(p, f"gxt2/{p.name}")
        for p in oxt_files:
            zf.write(p, f"oxt/{p.name}")
        zf.write(TOOLS_DIR / "extract_from_game.ps1", "tools/extract_from_game.ps1")
        zf.write(TOOLS_DIR / "localize.py", "tools/localize.py")
        zf.write(TOOLS_DIR / "gxt2.py", "tools/gxt2.py")
        for cfg in sorted((ROOT / "config").glob("*.json")):
            zf.write(cfg, f"config/{cfg.name}")
        for doc in doc_names:
            dp = ROOT / doc
            if dp.is_file():
                zf.write(dp, doc)

    print(f"Built portable ZIP: {PORTABLE_ZIP_PATH} ({PORTABLE_ZIP_PATH.stat().st_size} bytes)")

    # Write SHA256SUMS.txt
    sha_lines = [
        f"{sha256_file(OIV_PATH)}  {OIV_PATH.name}",
        f"{sha256_file(PORTABLE_ZIP_PATH)}  {PORTABLE_ZIP_PATH.name}",
    ]
    for p in gxt2_files:
        sha_lines.append(f"{sha256_file(p)}  gtav-zhhk-v0.1.0-gxt2/{p.name}")
    SHA_PATH.write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    print(f"Wrote {SHA_PATH} ({len(sha_lines)} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
