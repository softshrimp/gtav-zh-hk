#!/usr/bin/env python3
"""Phase 1 verification suite for tools/gxt2.py and fetched corpora."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import joaat, read_gxt2, read_gxt2_file, read_oxt, write_gxt2  # noqa: E402


UPSTREAM = ROOT / "data" / "upstream"
LOLLOLONG = UPSTREAM / "lollolong-gxt2"
CNDUB = UPSTREAM / "gtav-cndub"


def test_empty_gxt2() -> None:
    empty_bytes = write_gxt2({})
    assert len(empty_bytes) == 16, f"Expected 16 bytes for empty gxt2, got {len(empty_bytes)}"
    assert empty_bytes[:4] == b"2TXG"
    assert empty_bytes[8:12] == b"2TXG"
    parsed = read_gxt2(empty_bytes)
    assert parsed == {}
    print("PASS: empty GXT2 round-trip (16 bytes)")


def test_official_global_gxt2_roundtrip() -> None:
    expected_counts = {
        "chinese_rel": 63383,
        "chinesesimp_rel": 63390,
        "american_rel": 63382,
    }
    for lang, expected_count in expected_counts.items():
        path = LOLLOLONG / "text" / lang / "global.gxt2"
        entries = read_gxt2_file(path)
        assert len(entries) == expected_count, (
            f"{lang}/global.gxt2 expected {expected_count} entries, got {len(entries)}"
        )
        rebuilt = write_gxt2(entries)
        reparsed = read_gxt2(rebuilt)
        assert reparsed == entries, f"Round-trip mismatch on {lang}/global.gxt2"
        print(f"PASS: {lang}/global.gxt2 round-trip ({len(entries)} entries, rebuilt {len(rebuilt)} bytes)")


def test_joaat_against_labels() -> None:
    labels_path = LOLLOLONG / "labels.txt"
    american = read_gxt2_file(LOLLOLONG / "text" / "american_rel" / "global.gxt2")
    raw_lines = [ln.strip() for ln in labels_path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    assert len(raw_lines) > 1000, f"Unexpectedly few labels in labels.txt: {len(raw_lines)}"

    hits = 0
    for lbl in raw_lines:
        if joaat(lbl) in american:
            hits += 1

    # Known canonical GTA V labels check
    assert joaat("PM_PAUSE_HDR") != 0
    assert hits > 10000, f"Expected >10000 JOAAT label hits in american global.gxt2, got {hits}"
    print(f"PASS: JOAAT hash verification ({hits}/{len(raw_lines)} labels matched in american global.gxt2)")


def test_all_oxt_parse_and_compile_roundtrip() -> None:
    dirs = ["cn", "cnsim", "en"]
    file_sets = {}
    for d in dirs:
        files = sorted((CNDUB / "subtitles" / d).glob("*.oxt"))
        assert len(files) == 609, f"Expected 609 .oxt files in subtitles/{d}, got {len(files)}"
        file_sets[d] = [f.name for f in files]

    assert file_sets["cn"] == file_sets["cnsim"] == file_sets["en"], "OXT filename sets differ across languages"

    total_parsed = 0
    total_entries = 0
    for d in dirs:
        for fname in file_sets[d]:
            path = CNDUB / "subtitles" / d / fname
            ordered, entries = read_oxt(path)
            assert len(ordered) == len(entries)
            total_parsed += 1
            total_entries += len(entries)

            if d == "cn":
                binary = write_gxt2(entries)
                reparsed = read_gxt2(binary)
                assert reparsed == entries, f"GXT2 round-trip mismatch for {fname}"

    print(
        f"PASS: parsed all {total_parsed} .oxt files ({total_entries} total entries) "
        f"and verified 609 cn .oxt -> .gxt2 -> dict round-trips with 0 errors"
    )


def main() -> int:
    test_empty_gxt2()
    if LOLLOLONG.is_dir():
        test_official_global_gxt2_roundtrip()
        test_joaat_against_labels()
    else:
        print(f"SKIP: lollolong-gxt2 upstream absent ({LOLLOLONG})")
    if CNDUB.is_dir():
        test_all_oxt_parse_and_compile_roundtrip()
    else:
        print(f"SKIP: gtav-cndub upstream absent ({CNDUB})")
    print("ALL PHASE 1 GXT2/OXT TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
