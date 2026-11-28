#!/usr/bin/env python3
"""Build portable GTA V Enhanced zh-HK v0.2.0 package without Rockstar RPF or third-party binaries."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_LOCALIZED_DIR = ROOT_DIR / "work" / "enhanced_1158_16" / "localized"
DEFAULT_MANIFEST_PATH = ROOT_DIR / "work" / "enhanced_1158_16" / "extracted" / "manifest.json"
DEFAULT_QA_PATH = ROOT_DIR / "data" / "ledger" / "enhanced_1158_16_qa.json"
DEFAULT_ZIP_PATH = ROOT_DIR / "dist" / "GTAV-Enhanced-zhHK-v0.2.0-portable.zip"
DEFAULT_SUMS_PATH = ROOT_DIR / "dist" / "SHA256SUMS-enhanced-v0.2.0.txt"

FORBIDDEN_EXTS = {".rpf", ".asi", ".dll", ".exe"}
EXPECTED_GXT2_COUNT = 1547
FIXED_ZIP_TIME = (2026, 11, 22, 0, 0, 0)


def sha256_file(path: Path) -> str:
    """Return lowercase hexadecimal SHA-256 digest for a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def write_zip_bytes(zf: zipfile.ZipFile, arcname: str, data: bytes) -> None:
    """Write bytes to a ZipFile with deterministic timestamp and UTF-8 filename."""
    info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.flag_bits |= 0x800
    zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)


def write_zip_file(zf: zipfile.ZipFile, src: Path, arcname: str) -> None:
    """Write a local file into the ZipFile while enforcing extension safety."""
    if src.suffix.lower() in FORBIDDEN_EXTS or Path(arcname).suffix.lower() in FORBIDDEN_EXTS:
        raise ValueError(f"Refusing to bundle forbidden binary type: {src}")
    write_zip_bytes(zf, arcname, src.read_bytes())


def sanitize_manifest(manifest_path: Path) -> bytes:
    """Load extract manifest (UTF-8 with or without BOM), strip local GtaDir path, keep chinese entries."""
    raw = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    raw["GtaDir"] = "<GTA_V_ENHANCED_DIR>"
    raw["Items"] = [item for item in raw.get("Items", []) if item.get("Language") == "chinese"]
    return (json.dumps(raw, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build_enhanced_portable_zip(
    localized_dir: Path,
    manifest_path: Path,
    qa_path: Path,
    out_zip: Path,
    sums_path: Path,
) -> tuple[Path, str, int]:
    """Assemble and verify GTAV-Enhanced-zhHK-v0.2.0-portable.zip + SHA256SUMS."""
    if not localized_dir.is_dir():
        raise FileNotFoundError(f"Localized directory not found: {localized_dir}")
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Extract manifest not found: {manifest_path}")
    if not qa_path.is_file():
        raise FileNotFoundError(f"QA report not found: {qa_path}")

    gxt2_files = sorted(localized_dir.rglob("*.gxt2"))
    if len(gxt2_files) != EXPECTED_GXT2_COUNT:
        raise ValueError(f"Expected {EXPECTED_GXT2_COUNT} localized .gxt2 files, found {len(gxt2_files)}")

    sanitized_manifest_bytes = sanitize_manifest(manifest_path)

    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in gxt2_files:
            rel = p.relative_to(localized_dir).as_posix()
            write_zip_file(zf, p, f"gxt2/{rel}")

        write_zip_bytes(zf, "manifest_enhanced_1158_16.json", sanitized_manifest_bytes)

        for cfg in sorted((ROOT_DIR / "config").glob("*.json")):
            write_zip_file(zf, cfg, f"config/{cfg.name}")

        for pattern in ("*.py", "*.ps1"):
            for tool in sorted((ROOT_DIR / "tools").glob(pattern)):
                write_zip_file(zf, tool, f"tools/{tool.name}")

        for doc_name in ("README.md", "COMPATIBILITY.md", "VALIDATION.md", "CHANGELOG.md"):
            doc_path = ROOT_DIR / doc_name
            if not doc_path.is_file():
                raise FileNotFoundError(f"Missing required doc: {doc_path}")
            write_zip_file(zf, doc_path, doc_name)

        write_zip_file(zf, qa_path, "data/ledger/enhanced_1158_16_qa.json")

        font_json = ROOT_DIR / "data" / "real_font_glyphs.json"
        if font_json.is_file():
            write_zip_file(zf, font_json, "data/real_font_glyphs.json")

    with zipfile.ZipFile(out_zip, "r") as zf:
        bad_entry = zf.testzip()
        if bad_entry is not None:
            raise RuntimeError(f"Corrupt ZIP entry detected: {bad_entry}")
        names = zf.namelist()
        bundled_gxt2 = sum(1 for n in names if n.lower().endswith(".gxt2"))
        forbidden = [n for n in names if Path(n).suffix.lower() in FORBIDDEN_EXTS]
        if forbidden:
            raise RuntimeError(f"Forbidden binaries found inside ZIP: {forbidden}")
        if bundled_gxt2 != EXPECTED_GXT2_COUNT:
            raise RuntimeError(f"ZIP .gxt2 count mismatch: {bundled_gxt2} != {EXPECTED_GXT2_COUNT}")

    zip_sha = sha256_file(out_zip)
    sums_path.write_text(f"{zip_sha}  {out_zip.name}\n", encoding="utf-8")
    return out_zip, zip_sha, len(names)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build GTA V Enhanced zh-HK v0.2.0 portable ZIP")
    parser.add_argument("--localized-dir", type=Path, default=DEFAULT_LOCALIZED_DIR)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    parser.add_argument("--qa-json", type=Path, default=DEFAULT_QA_PATH)
    parser.add_argument("--out-zip", type=Path, default=DEFAULT_ZIP_PATH)
    parser.add_argument("--out-sums", type=Path, default=DEFAULT_SUMS_PATH)
    args = parser.parse_args(argv)

    out_zip, zip_sha, total_entries = build_enhanced_portable_zip(
        args.localized_dir, args.manifest, args.qa_json, args.out_zip, args.out_sums
    )
    print(
        f"Built {out_zip} ({out_zip.stat().st_size} bytes, {total_entries} ZIP entries, "
        f"gxt2={EXPECTED_GXT2_COUNT}, testzip=OK)\nSHA256={zip_sha}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
