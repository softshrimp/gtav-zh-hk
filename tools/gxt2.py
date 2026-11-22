#!/usr/bin/env python3
"""Bidirectional RAGE GXT2 binary and OpenIV OXT text codec for GTA V."""

from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path
from typing import Iterable


GXT2_MAGIC = b"2TXG"
KEY_VALUE_RE = re.compile(r"^[ \t]*([^=]+?)[ \t]*=[ \t]?(.*)$")


def joaat(text: str) -> int:
    """Compute GTA V Jenkins one-at-a-time 32-bit unsigned hash (ASCII lowercase)."""
    h = 0
    for b in text.lower().encode("utf-8"):
        h = (h + b) & 0xFFFFFFFF
        h = (h + ((h << 10) & 0xFFFFFFFF)) & 0xFFFFFFFF
        h = (h ^ (h >> 6)) & 0xFFFFFFFF
    h = (h + ((h << 3) & 0xFFFFFFFF)) & 0xFFFFFFFF
    h = (h ^ (h >> 11)) & 0xFFFFFFFF
    h = (h + ((h << 15) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return h


def parse_key(raw_key: str) -> int:
    """Parse hex hash (0x...) or compute JOAAT hash for a text label."""
    key = raw_key.strip()
    if key.startswith(("0x", "0X")):
        return int(key, 16) & 0xFFFFFFFF
    return joaat(key)


def read_gxt2(data: bytes) -> dict[int, str]:
    """Read a Little-Endian GTA V PC .gxt2 binary buffer into {hash_u32: text}."""
    if len(data) < 16:
        raise ValueError(f"GXT2 buffer too small ({len(data)} bytes)")

    magic1, n_records = struct.unpack_from("<4sI", data, 0)
    if magic1 != GXT2_MAGIC:
        raise ValueError(f"Unexpected GXT2 header magic: {magic1!r}")

    table_end = 8 + n_records * 8
    if len(data) < table_end + 8:
        raise ValueError(
            f"Truncated GXT2 table: expected at least {table_end + 8} bytes, got {len(data)}"
        )

    entries_meta: list[tuple[int, int]] = []
    for i in range(n_records):
        h, offset = struct.unpack_from("<II", data, 8 + i * 8)
        entries_meta.append((h, offset))

    magic2, end_offset = struct.unpack_from("<4sI", data, table_end)
    if magic2 != GXT2_MAGIC:
        raise ValueError(f"Unexpected GXT2 data magic: {magic2!r}")
    if end_offset > len(data):
        raise ValueError(
            f"Invalid GXT2 end_offset {end_offset} exceeds buffer size {len(data)}"
        )

    data_start = table_end + 8
    result: dict[int, str] = {}
    for h, offset in entries_meta:
        if offset < data_start or offset >= end_offset:
            raise ValueError(
                f"Offset {offset} for hash 0x{h:08X} out of bounds [{data_start}, {end_offset})"
            )
        nul = data.find(b"\x00", offset, end_offset)
        if nul == -1:
            raise ValueError(f"Unterminated string at offset {offset} for hash 0x{h:08X}")
        raw_bytes = data[offset:nul]
        try:
            text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(
                f"Invalid UTF-8 for hash 0x{h:08X} at offset {offset}: {exc}"
            ) from exc
        if h in result:
            raise ValueError(f"Duplicate hash 0x{h:08X} in GXT2")
        result[h] = text

    return result


def read_gxt2_file(path: Path) -> dict[int, str]:
    return read_gxt2(path.read_bytes())


def write_gxt2(entries: dict[int, str]) -> bytes:
    """Serialize {hash_u32: text} into a Little-Endian GTA V PC .gxt2 binary buffer.

    Entries are sorted ascending by unsigned 32-bit hash for RAGE binary search.
    """
    sorted_items = sorted(entries.items(), key=lambda kv: kv[0] & 0xFFFFFFFF)
    n_records = len(sorted_items)
    data_start = 8 + n_records * 8 + 8

    header_parts = [struct.pack("<4sI", GXT2_MAGIC, n_records)]
    string_chunks: list[bytes] = []
    current_offset = data_start

    for h, text in sorted_items:
        h_u32 = h & 0xFFFFFFFF
        encoded = text.encode("utf-8") + b"\x00"
        header_parts.append(struct.pack("<II", h_u32, current_offset))
        string_chunks.append(encoded)
        current_offset += len(encoded)

    total_size = current_offset
    header_parts.append(struct.pack("<4sI", GXT2_MAGIC, total_size))
    return b"".join(header_parts) + b"".join(string_chunks)


def write_gxt2_file(path: Path, entries: dict[int, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(write_gxt2(entries))


def read_oxt(path: Path) -> tuple[list[tuple[str, int, str]], dict[int, str]]:
    """Parse an OpenIV .oxt text table file.

    Returns:
        (ordered_items, entries_by_hash)
        where ordered_items is [(raw_key, hash_u32, text), ...].
    """
    raw = path.read_text(encoding="utf-8-sig")
    lines = raw.splitlines()
    if not lines:
        raise ValueError(f"Empty OXT file: {path}")

    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx >= len(lines) or not lines[idx].strip().startswith("Version"):
        raise ValueError(f"Missing Version header in {path}")
    idx += 1

    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx >= len(lines):
        return [], {}
    if lines[idx].strip() != "{":
        raise ValueError(f"Missing opening '{{' in {path}")
    idx += 1

    ordered: list[tuple[str, int, str]] = []
    entries: dict[int, str] = {}
    found_close = False

    while idx < len(lines):
        line = lines[idx]
        idx += 1
        stripped = line.strip()
        if not stripped:
            continue
        if stripped == "}":
            found_close = True
            break
        m = KEY_VALUE_RE.match(line)
        if not m:
            raise ValueError(f"Unparseable line {idx} in {path}: {line!r}")
        raw_key, value = m.group(1), m.group(2)
        h = parse_key(raw_key)
        if h in entries:
            raise ValueError(
                f"Duplicate/colliding hash 0x{h:08X} (key={raw_key}) in {path}"
            )
        ordered.append((raw_key, h, value))
        entries[h] = value

    if not found_close:
        raise ValueError(f"Missing closing '}}' in {path}")

    return ordered, entries


def write_oxt(path: Path, items: Iterable[tuple[str, str]]) -> None:
    """Write an OpenIV .oxt file with UTF-8 BOM, CRLF line endings, and Version 2 30 header."""
    path.parent.mkdir(parents=True, exist_ok=True)
    out_lines = ["Version 2 30", "{"]
    for raw_key, value in items:
        out_lines.append(f"\t{raw_key} = {value}")
    out_lines.append("}")
    content = "\r\n".join(out_lines) + "\r\n"
    path.write_bytes(b"\xef\xbb\xbf" + content.encode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GTA V GXT2 / OXT converter")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_g2o = sub.add_parser("gxt2-to-oxt", help="Convert .gxt2 to .oxt")
    p_g2o.add_argument("input", type=Path)
    p_g2o.add_argument("output", type=Path)

    p_o2g = sub.add_parser("oxt-to-gxt2", help="Convert .oxt to .gxt2")
    p_o2g.add_argument("input", type=Path)
    p_o2g.add_argument("output", type=Path)

    p_hash = sub.add_parser("hash", help="Compute JOAAT hash for label(s)")
    p_hash.add_argument("labels", nargs="+")

    args = parser.parse_args(argv)
    if args.cmd == "gxt2-to-oxt":
        entries = read_gxt2_file(args.input)
        items = [(f"0x{h:08X}", v) for h, v in sorted(entries.items())]
        write_oxt(args.output, items)
        print(f"Wrote {len(items)} entries to {args.output}")
        return 0

    if args.cmd == "oxt-to-gxt2":
        _, entries = read_oxt(args.input)
        write_gxt2_file(args.output, entries)
        print(f"Wrote {len(entries)} entries to {args.output}")
        return 0

    if args.cmd == "hash":
        for lbl in args.labels:
            print(f"{lbl} -> 0x{joaat(lbl):08X}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
