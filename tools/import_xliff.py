#!/usr/bin/env python3
"""Parse edited XLIFF 1.2 / SDLXLIFF files and verify lossless round-trip or export overrides."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import read_gxt2_file  # noqa: E402
from localize import _resolve_en_candidate, is_cjk  # noqa: E402


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def extract_element_text(elem: ET.Element) -> str:
    """Reconstruct exact string from XLIFF <source>/<target>, flattening <ph>/<g>/<mrk>."""
    parts: list[str] = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        lname = local_name(child.tag)
        if lname in ("ph", "g", "mrk", "bpt", "ept", "it", "x", "bx", "ex"):
            parts.append(extract_element_text(child))
        else:
            parts.append(extract_element_text(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts)


def parse_xliff(xliff_path: Path) -> list[dict]:
    tree = ET.parse(xliff_path)
    root = tree.getroot()
    units: list[dict] = []
    for elem in root.iter():
        if local_name(elem.tag) != "trans-unit":
            continue
        uid = elem.attrib.get("id", "")
        resname = elem.attrib.get("resname", "")
        src_el = None
        tgt_el = None
        orig_tw = ""
        for ch in elem:
            ln = local_name(ch.tag)
            if ln == "source":
                src_el = ch
            elif ln == "target":
                tgt_el = ch
            elif ln == "note" and ch.attrib.get("from") == "orig_tw":
                orig_tw = extract_element_text(ch)
        if src_el is None or tgt_el is None:
            continue
        units.append({
            "id": uid,
            "resname": resname,
            "source": extract_element_text(src_el),
            "target": extract_element_text(tgt_el),
            "orig_tw": orig_tw,
        })
    return units


def build_localized_index(orig_dir: Path, en_dir: Path, loc_dir: Path) -> dict[str, tuple[str, str]]:
    idx: dict[str, tuple[str, str]] = {}
    for p in sorted(orig_dir.rglob("*.gxt2")):
        rel = p.relative_to(orig_dir)
        om = read_gxt2_file(p)
        lm = read_gxt2_file(loc_dir / rel)
        ec = _resolve_en_candidate(en_dir, rel, p.name)
        em = read_gxt2_file(ec) if ec else {}
        for h, orig_tw in om.items():
            if not is_cjk(orig_tw):
                continue
            en_txt = em.get(h, "").strip()
            if not en_txt:
                continue
            key = hashlib.sha256((orig_tw + "\0" + en_txt).encode("utf-8")).hexdigest()
            if key not in idx:
                idx[key] = (en_txt, lm[h])
    return idx


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify or import edited XLIFF 1.2 / SDLXLIFF")
    parser.add_argument("xliff", type=Path, help="Input .xliff/.sdlxliff file or directory")
    parser.add_argument("--verify-roundtrip", action="store_true", help="Verify 100% lossless match against localized/")
    parser.add_argument("--out-overrides", type=Path, help="Write changed segments to overrides JSON")
    parser.add_argument("--orig-dir", type=Path, default=ROOT / "work" / "enhanced_1158_16" / "extracted" / "chinese")
    parser.add_argument("--en-dir", type=Path, default=ROOT / "work" / "enhanced_1158_16" / "extracted" / "american")
    parser.add_argument("--loc-dir", type=Path, default=ROOT / "work" / "enhanced_1158_16" / "localized")
    args = parser.parse_args()

    if args.xliff.is_dir():
        xfiles = sorted(list(args.xliff.rglob("*.xliff")) + list(args.xliff.rglob("*.sdlxliff")))
    else:
        xfiles = [args.xliff]
    units: list[dict] = []
    for xf in xfiles:
        units.extend(parse_xliff(xf))
    print(f"Parsed {len(units)} <trans-unit> segments from {len(xfiles)} file(s) ({args.xliff.name})")

    if args.verify_roundtrip or args.out_overrides:
        baseline = build_localized_index(args.orig_dir, args.en_dir, args.loc_dir)
        diffs: list[dict] = []
        missing = 0
        for u in units:
            hit = baseline.get(u["id"])
            if hit is None:
                missing += 1
                continue
            exp_en, exp_hk = hit
            if u["target"] != exp_hk:
                diffs.append({
                    "key": u["id"],
                    "resname": u["resname"],
                    "en": exp_en,
                    "orig_tw": u["orig_tw"],
                    "old_hk": exp_hk,
                    "new_hk": u["target"],
                })
        print(f"Round-trip check: checked={len(units)}, missing={missing}, diffs={len(diffs)}")
        if args.verify_roundtrip and (missing > 0 or diffs):
            for d in diffs[:5]:
                print("  DIFF:", d)
            return 1
        if args.out_overrides:
            out_obj = {
                "description": f"Human polish overrides imported from {args.xliff.name}",
                "count": len(diffs),
                "entries": {
                    d["key"]: {
                        "hk": d["new_hk"],
                        "en": d["en"],
                        "orig_tw": d["orig_tw"],
                        "error_type": "human_polish",
                        "evidence": f"Imported from {args.xliff.name}",
                    }
                    for d in diffs
                },
            }
            args.out_overrides.write_text(json.dumps(out_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Wrote {len(diffs)} changed overrides -> {args.out_overrides}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
