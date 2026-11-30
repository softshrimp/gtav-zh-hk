#!/usr/bin/env python3
"""Integrate Stage 2 approved semantic fixes into config/overrides_semantic.json and docs/semantic-corrections.json."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from localize import is_cjk, split_protected_spans  # noqa: E402
from verify import (  # noqa: E402
    ANGLE_RE,
    FORBIDDEN_CANTONESE_CHARS,
    FORBIDDEN_SC_CHARS,
    FORBIDDEN_TW_TERMS,
    REAL_FONT_CP,
    TILDE_RE,
    has_trailing_period,
    strip_protected,
)

CORE3_DIR = ROOT / "work" / "enhanced_1158_16" / "semantic_review" / "core3_s2_25"
DLC_DIR = ROOT / "work" / "enhanced_1158_16" / "semantic_review" / "dlc_s2_25"
OUT_OVERRIDES = ROOT / "config" / "overrides_semantic.json"
OUT_DOCS = ROOT / "docs" / "semantic-corrections.json"

PROMPT_FORBIDDEN_TERMS = [
    "他媽", "媽的", "去你的", "去他的", "去你媽", "去他媽",
    "您", "着", "杜利華", "老杜",
]


def composite_key(orig_tw: str, en: str) -> str:
    return hashlib.sha256((orig_tw + "\0" + en.strip()).encode("utf-8")).hexdigest()


def validate_entry(entry: dict[str, Any]) -> list[str]:
    reasons: list[str] = []
    orig_tw = entry.get("orig_tw", "")
    fixed_hk = entry.get("fixed_hk", "")
    en = entry.get("en", "")

    if not fixed_hk or not is_cjk(orig_tw):
        reasons.append("empty_or_non_cjk")
        return reasons

    unprot = strip_protected(fixed_hk)

    sc_hits = [ch for ch in unprot if ch in FORBIDDEN_SC_CHARS]
    if sc_hits:
        reasons.append(f"sc_chars:{''.join(sorted(set(sc_hits)))}")

    cant_hits = [ch for ch in unprot if ch in FORBIDDEN_CANTONESE_CHARS]
    if cant_hits:
        reasons.append(f"cantonese_chars:{''.join(sorted(set(cant_hits)))}")

    for term in PROMPT_FORBIDDEN_TERMS:
        if term in unprot:
            reasons.append(f"forbidden_term:{term}")

    for tw_term in FORBIDDEN_TW_TERMS:
        check_text = unprot.replace("扶手電梯", "") if tw_term == "電梯" else unprot
        if tw_term in check_text:
            reasons.append(f"tw_term:{tw_term}")

    if REAL_FONT_CP is not None:
        bad_glyphs = [
            ch for ch in fixed_hk
            if ord(ch) > 0x7F and ord(ch) not in REAL_FONT_CP and ch not in orig_tw and ord(ch) != 0xB5
        ]
        if bad_glyphs:
            reasons.append(f"missing_font_glyphs:{''.join(sorted(set(bad_glyphs)))}")

    if Counter(TILDE_RE.findall(fixed_hk)) != Counter(TILDE_RE.findall(orig_tw)):
        reasons.append("tilde_mismatch")

    if Counter(ANGLE_RE.findall(fixed_hk)) != Counter(ANGLE_RE.findall(orig_tw)):
        reasons.append("angle_mismatch")

    if fixed_hk.count("\u00b5") != orig_tw.count("\u00b5"):
        reasons.append("mu_mismatch")

    if has_trailing_period(fixed_hk):
        reasons.append("trailing_period")

    return reasons


def load_split(split_name: str, directory: Path) -> list[tuple[str, dict[str, Any]]]:
    files = sorted(directory.glob("v_*.json"))
    items: list[tuple[str, dict[str, Any]]] = []
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        for entry in data.get("approved", []):
            items.append((split_name, entry))
    return items


def main() -> int:
    core3_raw = load_split("core3", CORE3_DIR)
    dlc_raw = load_split("dlc", DLC_DIR)

    seen: dict[str, tuple[str, dict[str, Any]]] = {}
    dup_dropped = 0

    for split_name, entry in core3_raw + dlc_raw:
        orig_tw = entry.get("orig_tw", "")
        en = entry.get("en", "")
        key = composite_key(orig_tw, en)
        if key in seen:
            dup_dropped += 1
            continue
        seen[key] = (split_name, entry)

    valid_entries: dict[str, dict[str, Any]] = {}
    docs_list: list[dict[str, Any]] = []
    dropped_validation: list[dict[str, Any]] = []
    by_split: Counter[str] = Counter()
    by_error_type: Counter[str] = Counter()

    for key, (split_name, entry) in seen.items():
        reasons = validate_entry(entry)
        if reasons:
            dropped_validation.append({
                "key": key,
                "split": split_name,
                "file": entry.get("file", ""),
                "hash": entry.get("hash", ""),
                "reasons": reasons,
                "fixed_hk": entry.get("fixed_hk", "")[:120],
            })
            continue

        by_split[split_name] += 1
        err_type = entry.get("error_type", "unknown")
        by_error_type[err_type] += 1

        valid_entries[key] = {
            "hk": entry["fixed_hk"],
            "en": entry["en"],
            "orig_tw": entry["orig_tw"],
            "error_type": err_type,
            "evidence": entry.get("evidence", ""),
            "file": entry.get("file", ""),
            "hash": entry.get("hash", ""),
        }
        docs_list.append({
            "split": split_name,
            "file": entry.get("file", ""),
            "hash": entry.get("hash", ""),
            "en": entry["en"],
            "orig_tw": entry["orig_tw"],
            "cur_hk": entry.get("cur_hk", ""),
            "fixed_hk": entry["fixed_hk"],
            "error_type": err_type,
            "evidence": entry.get("evidence", ""),
        })

    stats = {
        "core3_raw": len(core3_raw),
        "dlc_raw": len(dlc_raw),
        "total_raw": len(core3_raw) + len(dlc_raw),
        "duplicates_dropped": dup_dropped,
        "validation_dropped": len(dropped_validation),
        "total_verified": len(valid_entries),
        "by_split": dict(sorted(by_split.items())),
        "by_error_type": dict(sorted(by_error_type.items(), key=lambda kv: (-kv[1], kv[0]))),
    }

    overrides_payload = {
        "description": "Stage 2 verified semantic mistranslation overrides for GTA V Enhanced zh-Hant-HK (keyed by sha256(orig_tw + '\\0' + en.strip()), Core 3 precedence).",
        "stats": stats,
        "entries": valid_entries,
    }
    OUT_OVERRIDES.parent.mkdir(parents=True, exist_ok=True)
    OUT_OVERRIDES.write_text(json.dumps(overrides_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    docs_payload = {
        "total": len(docs_list),
        "by_split": stats["by_split"],
        "by_error_type": stats["by_error_type"],
        "corrections": docs_list,
    }
    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    OUT_DOCS.write_text(json.dumps(docs_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if dropped_validation:
        print(f"\nDropped {len(dropped_validation)} entries failing validation:")
        for d in dropped_validation[:30]:
            print(f"  - [{d['split']}] {d['file']} {d['hash']} {d['reasons']}: {d['fixed_hk']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
