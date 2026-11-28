#!/usr/bin/env python3
"""Build original GTAVHKP1 512-byte sector-delta patches for GTA V Enhanced Core 3 RPFs.

Reads vanilla RPFs and localized mods/ RPFs strictly read-only, matches 512-byte
aligned sectors, and writes GZip-compressed opcode streams (.hkp) + manifest.json.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import struct
import sys
from pathlib import Path

MAGIC = b"GTAVHKP1"
SECTOR_SIZE = 512
OP_EOF = 0x00
OP_COPY = 0x01
OP_LITERAL = 0x02

CORE3_TARGETS = [
    ("update\\update2.rpf", "core3_update2.hkp"),
    ("x64b.rpf", "core3_x64b.hkp"),
    ("update\\update.rpf", "core3_update.hkp"),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_sector_patch(src_path: Path, dst_path: Path, out_hkp: Path) -> dict:
    src_b = src_path.read_bytes()
    dst_b = dst_path.read_bytes()

    src_sha_bytes = hashlib.sha256(src_b).digest()
    dst_sha_bytes = hashlib.sha256(dst_b).digest()

    # Index first occurrence of each 512-byte sector in source RPF.
    idx: dict[bytes, int] = {}
    n_src_full = len(src_b) // SECTOR_SIZE
    for sec in range(n_src_full):
        off = sec * SECTOR_SIZE
        blk = src_b[off : off + SECTOR_SIZE]
        h = hashlib.blake2b(blk, digest_size=8).digest()
        if h not in idx:
            idx[h] = sec

    body_buf = io.BytesIO()
    n_dst_sectors = (len(dst_b) + SECTOR_SIZE - 1) // SECTOR_SIZE

    pending_copy_start = -1
    pending_copy_count = 0
    pending_lit = bytearray()

    def flush_copy() -> None:
        nonlocal pending_copy_start, pending_copy_count
        if pending_copy_count > 0:
            body_buf.write(struct.pack("<BII", OP_COPY, pending_copy_start, pending_copy_count))
            pending_copy_start = -1
            pending_copy_count = 0

    def flush_lit() -> None:
        if pending_lit:
            body_buf.write(struct.pack("<BI", OP_LITERAL, len(pending_lit)))
            body_buf.write(pending_lit)
            pending_lit.clear()

    copied_bytes = 0
    literal_bytes = 0

    for dsec in range(n_dst_sectors):
        off = dsec * SECTOR_SIZE
        blk = dst_b[off : off + SECTOR_SIZE]
        matched_sec = -1
        if len(blk) == SECTOR_SIZE:
            h = hashlib.blake2b(blk, digest_size=8).digest()
            cand = idx.get(h)
            if cand is not None:
                coff = cand * SECTOR_SIZE
                if src_b[coff : coff + SECTOR_SIZE] == blk:
                    matched_sec = cand

        if matched_sec >= 0:
            flush_lit()
            if pending_copy_count > 0 and matched_sec == pending_copy_start + pending_copy_count:
                pending_copy_count += 1
            else:
                flush_copy()
                pending_copy_start = matched_sec
                pending_copy_count = 1
            copied_bytes += SECTOR_SIZE
        else:
            flush_copy()
            pending_lit.extend(blk)
            literal_bytes += len(blk)
            if len(pending_lit) >= 1024 * 1024:
                flush_lit()

    flush_copy()
    flush_lit()
    body_buf.write(struct.pack("<B", OP_EOF))

    out_hkp.parent.mkdir(parents=True, exist_ok=True)
    with out_hkp.open("wb") as f:
        header = struct.pack(
            "<8sIQQ32s32s",
            MAGIC,
            SECTOR_SIZE,
            len(src_b),
            len(dst_b),
            src_sha_bytes,
            dst_sha_bytes,
        )
        assert len(header) == 92
        f.write(header)
        with gzip.GzipFile(fileobj=f, mode="wb", compresslevel=6, mtime=0) as gz:
            gz.write(body_buf.getvalue())

    patch_bytes = out_hkp.read_bytes()
    return {
        "src_sha256": src_sha_bytes.hex(),
        "src_bytes": len(src_b),
        "dst_sha256": dst_sha_bytes.hex(),
        "dst_bytes": len(dst_b),
        "patch_sha256": sha256_bytes(patch_bytes),
        "patch_bytes": len(patch_bytes),
        "copied_bytes": copied_bytes,
        "literal_bytes": literal_bytes,
    }


def verify_patch_in_memory(src_path: Path, hkp_path: Path) -> str:
    src_b = src_path.read_bytes()
    raw = hkp_path.read_bytes()
    magic, sec_sz, src_len, dst_len, src_sha_b, dst_sha_b = struct.unpack_from("<8sIQQ32s32s", raw, 0)
    assert magic == MAGIC, f"Bad magic {magic!r}"
    assert sec_sz == SECTOR_SIZE
    assert len(src_b) == src_len
    assert hashlib.sha256(src_b).digest() == src_sha_b

    stream = gzip.decompress(raw[92:])
    pos = 0
    out = bytearray()
    while pos < len(stream):
        op = stream[pos]
        pos += 1
        if op == OP_EOF:
            break
        if op == OP_COPY:
            ssec, cnt = struct.unpack_from("<II", stream, pos)
            pos += 8
            off = ssec * sec_sz
            out.extend(src_b[off : off + cnt * sec_sz])
        elif op == OP_LITERAL:
            blen = struct.unpack_from("<I", stream, pos)[0]
            pos += 4
            out.extend(stream[pos : pos + blen])
            pos += blen
        else:
            raise ValueError(f"Unknown opcode {op}")

    assert len(out) == dst_len, f"Length mismatch {len(out)} != {dst_len}"
    got_sha = hashlib.sha256(out).digest()
    assert got_sha == dst_sha_b, "Output SHA-256 mismatch!"
    return got_sha.hex()


def main() -> int:
    parser = argparse.ArgumentParser(description="Build GTAVHKP1 512-byte sector delta patches")
    parser.add_argument(
        "--gta-dir",
        type=Path,
        default=Path(r"C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V Enhanced"),
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "work" / "release_010" / "payload",
    )
    parser.add_argument("--version", default="0.10")
    args = parser.parse_args()

    entries = []
    total_patch = 0
    for rel_path, patch_name in CORE3_TARGETS:
        src = args.gta_dir / rel_path
        dst = args.gta_dir / "mods" / rel_path
        if not src.is_file():
            raise FileNotFoundError(f"Missing vanilla RPF: {src}")
        if not dst.is_file():
            raise FileNotFoundError(f"Missing mods RPF: {dst}")

        out_hkp = args.out_dir / patch_name
        print(f"Diffing {rel_path} -> {patch_name}...")
        info = build_sector_patch(src, dst, out_hkp)
        verified_sha = verify_patch_in_memory(src, out_hkp)
        assert verified_sha == info["dst_sha256"]
        total_patch += info["patch_bytes"]
        entries.append(
            {
                "rel_path": rel_path,
                "patch_file": patch_name,
                **info,
            }
        )
        print(
            f"  patch={info['patch_bytes'] / 1e6:.2f} MB "
            f"(copied={info['copied_bytes'] / 1e6:.1f} MB, literal={info['literal_bytes'] / 1e6:.2f} MB) "
            f"[VERIFIED SHA256]"
        )

    manifest = {
        "format": "GTAVHKP1",
        "version": args.version,
        "author": "柔軟的蝦",
        "game": "Grand Theft Auto V Enhanced",
        "game_version": "1.0.1158.16",
        "build_id": "25971420",
        "sector_size": SECTOR_SIZE,
        "core3_rpfs": entries,
    }
    manifest_path = args.out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Total payload size: {total_patch / 1e6:.2f} MB -> {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
