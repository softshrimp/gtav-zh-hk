#!/usr/bin/env python3
"""Parse Scaleform GFX/SWF font libraries and report supported Unicode codepoints."""

from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path


def read_swf(data: bytes) -> bytes:
    sig = data[:3]
    if sig in (b"CFX", b"CWS"):
        return data[8:] and zlib.decompress(data[8:])
    if sig in (b"GFX", b"FWS"):
        return data[8:]
    raise ValueError(f"unknown signature {sig!r}")


def skip_rect(b: bytes) -> int:
    nbits = b[0] >> 3
    total = 5 + nbits * 4
    return (total + 7) // 8


def iter_tags(body: bytes):
    pos = skip_rect(body) + 4  # frame rate (2) + frame count (2)
    n = len(body)
    while pos + 2 <= n:
        code_len = struct.unpack_from("<H", body, pos)[0]
        pos += 2
        code = code_len >> 6
        length = code_len & 0x3F
        if length == 0x3F:
            length = struct.unpack_from("<I", body, pos)[0]
            pos += 4
        yield code, body[pos:pos + length]
        pos += length
        if code == 0:
            break


def parse_font_codes(code: int, payload: bytes):
    """Return (name, codepoints) for DefineFont2/3."""
    fid = struct.unpack_from("<H", payload, 0)[0]
    flags = payload[2]
    name_len = payload[4]
    name = payload[5:5 + name_len].decode("utf-8", "replace")
    pos = 5 + name_len
    nglyphs = struct.unpack_from("<H", payload, pos)[0]
    pos += 2
    has_layout = bool(flags & 0x80)
    wide_offsets = bool(flags & 0x08)
    wide_codes = bool(flags & 0x04)
    osz = 4 if wide_offsets else 2
    offsets = struct.unpack_from("<" + ("I" if wide_offsets else "H") * nglyphs, payload, pos)
    pos += osz * nglyphs
    code_table_off = struct.unpack_from("<I" if wide_offsets else "<H", payload, pos)[0]
    table_pos = pos + code_table_off
    csz = 2 if (wide_codes or code == 75) else 1
    codes = struct.unpack_from("<" + ("H" if csz == 2 else "B") * nglyphs, payload, table_pos)
    return fid, name, set(codes)


def parse_gfx(path: Path) -> dict:
    data = path.read_bytes()
    body = read_swf(data)
    fonts = []
    tagcount: dict[int, int] = {}
    for code, payload in iter_tags(body):
        tagcount[code] = tagcount.get(code, 0) + 1
        if code in (48, 75):
            try:
                fid, name, cps = parse_font_codes(code, payload)
                fonts.append({"id": fid, "name": name, "tag": code, "codes": cps})
            except Exception as exc:  # noqa: BLE001
                fonts.append({"error": str(exc), "tag": code})
    return {"fonts": fonts, "tags": tagcount}


def main() -> int:
    path = Path(sys.argv[1])
    res = parse_gfx(path)
    print(path.name, "tags:", dict(sorted(res["tags"].items())))
    for f in res["fonts"]:
        if "error" in f:
            print("  ERR", f)
            continue
        cps = f["codes"]
        print(f"  font id={f['id']} name={f['name']!r} tag={f['tag']} glyphs={len(cps)} "
              f"裡={0x88E1 in cps} 裏={0x88CF in cps} 著={0x8457 in cps} 着={0x7740 in cps}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
