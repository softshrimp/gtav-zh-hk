#!/usr/bin/env python3
"""7-Gate automated QA verifier for GTA V zh-HK localization outputs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import read_gxt2_file, read_oxt  # noqa: E402
from localize import _resolve_en_candidate, is_cjk, split_protected_spans  # noqa: E402


CONFIG_DIR = ROOT / "config"
UPSTREAM_DIR = ROOT / "data" / "upstream"
LOLLOLONG_DIR = UPSTREAM_DIR / "lollolong-gxt2"
CNDUB_DIR = UPSTREAM_DIR / "gtav-cndub"
DATA_DIR = ROOT / "data"
LEDGER_DIR = DATA_DIR / "ledger"
DIST_DIR = ROOT / "dist"
GXT2_OUT = DIST_DIR / "gtav-zhhk-v0.1.0-gxt2"
OXT_OUT = DIST_DIR / "gtav-zhhk-v0.1.0-oxt"

TILDE_RE = re.compile(r"~[^~\r\n]+~")
ANGLE_RE = re.compile(r"<[^>\r\n]+>")
TRAILING_TAG_RE = re.compile(
    r"(?:~(?:s|n|nrt|w|r|b|g|y|p|o|c|t|u|m|h|l|d|v|q|z|f|HUD_COLOUR_[^~]+)~|<br\s*/?>|</br>|\s)+$"
)
CLOSING_WRAPPERS = tuple("」』）］)]\"”’")

FORBIDDEN_SC_CHARS = set(
    "们这会时对为与关开无实体国万长东专书儿从义举么农几双发尽历厂应广处复学审导将层属归并当录数机条来构样权节简类网习声认让讲识证评试该说请读调谈论议记车马鱼鸟黄齐问间门电风飞钱铁链错键进运过还边达选远连线组经结给统续级验务报难势总红绿紧"
)
FORBIDDEN_CANTONESE_CHARS = set("嘅唔咗啲喺嘢佢哋冇畀嚟睇諗搵咁乜")
FORBIDDEN_TW_TERMS = [
    "什麼", "裡", "計畫", "砲", "汙", "身分", "儘快", "儘速", "儘量", "其它",
    "麥可", "崔佛", "好麥塢", "布雷恩郡", "葛羅夫街", "比佛利", "傑瑞德",
    "利金漫", "丘瑪墟", "古柯鹼", "計程車", "廂型車", "解析度", "品質",
    "硬體", "軟體", "網路", "屏幕", "鑰匙", "電梯", "嫌犯",
    "飛彈", "雷射", "駭客", "筆電", "客製化",
    "怪咖", "機歪", "胡扯", "鬼扯", "瞎扯", "扯淡",
    "您", "着", "他媽的", "媽的", "去你的", "去他的", "去你媽", "去他媽",
    "富蘭克林", "傑克森", "佛斯特", "艾佛瑞", "哈黎思", "辛西亞", "俱樂部",
    "杜利華", "老杜",
]
GAMEPAD_EN_RE = re.compile(r"\b(gamepad|controllers?|vibrat\w*)\b", re.IGNORECASE)

_REAL_FONT_PATH = Path(__file__).resolve().parent.parent / "data" / "real_font_glyphs.json"
REAL_FONT_CP: set[int] | None = (
    set(json.loads(_REAL_FONT_PATH.read_text(encoding="utf-8"))["codepoints"])
    if _REAL_FONT_PATH.is_file()
    else None
)
WORLD_CONTROLLER_RE = re.compile(r"(?:魚雷|號誌|碼頭|警報)控制器|控制器實驗室")


def is_big5_l1(ch: str) -> bool:
    try:
        b = ch.encode("big5")
    except UnicodeEncodeError:
        return False
    if len(b) != 2:
        return False
    hi, lo = b[0], b[1]
    return (0xA4 <= hi <= 0xC6) and not (hi == 0xC6 and lo > 0x7E)


def strip_protected(text: str) -> str:
    return "".join(chunk for is_prot, chunk in split_protected_spans(text) if not is_prot)


def has_trailing_period(text: str) -> bool:
    core = TRAILING_TAG_RE.sub("", text)
    if not core:
        return False
    idx = len(core)
    while idx > 0 and core[idx - 1] in CLOSING_WRAPPERS:
        idx -= 1
    inner = core[:idx]
    return inner.endswith("。") and not inner.endswith("。。")


def load_baseline() -> tuple[dict[str, dict[int, str]], dict[str, dict[int, str]]]:
    """Return ({filename_stem: {hash: orig_tw}}, {filename_stem: {hash: en}})"""
    l_cn = read_gxt2_file(LOLLOLONG_DIR / "text" / "chinese_rel" / "global.gxt2")
    l_en = read_gxt2_file(LOLLOLONG_DIR / "text" / "american_rel" / "global.gxt2")
    _, k_cn = read_oxt(CNDUB_DIR / "subtitles" / "cn" / "global.oxt")
    _, k_en = read_oxt(CNDUB_DIR / "subtitles" / "en" / "global.oxt")

    base_tw: dict[str, dict[int, str]] = {}
    base_en: dict[str, dict[int, str]] = {}

    merged_global = dict(k_cn)
    merged_global.update(l_cn)
    merged_en = dict(k_en)
    merged_en.update(l_en)
    base_tw["global"] = merged_global
    base_en["global"] = merged_en

    for p in sorted((CNDUB_DIR / "subtitles" / "cn").glob("*.oxt")):
        if p.name == "global.oxt":
            continue
        _, cm = read_oxt(p)
        _, em = read_oxt(CNDUB_DIR / "subtitles" / "en" / p.name)
        base_tw[p.stem] = cm
        base_en[p.stem] = em

    return base_tw, base_en


def _verify_gxt2_order(raw_bytes: bytes, label: str, g1_errors: list[str]) -> None:
    if len(raw_bytes) < 16:
        g1_errors.append(f"{label}: truncated gxt2 ({len(raw_bytes)} bytes)")
        return
    n_rec = int.from_bytes(raw_bytes[4:8], "little")
    raw_hashes = [
        int.from_bytes(raw_bytes[8 + i * 8 : 12 + i * 8], "little")
        for i in range(n_rec)
    ]
    if raw_hashes != sorted(raw_hashes):
        g1_errors.append(f"{label} hashes not sorted ascending")


def verify_file_maps(
    items: list[tuple[str, str, Path, Path | None, dict[int, str], dict[int, str]]],
    tier_a_chars: set[str],
    allow_mu_override: set[tuple[str, int]],
) -> tuple[bool, dict[str, Any]]:
    """Run Gates 1-7 across [(display_key, rule_stem, gxt_out_path, oxt_out_path, orig_map, en_map)]."""
    g1_errors: list[str] = []
    g2_errors: list[str] = []
    g3_errors: list[str] = []
    g4_errors: list[str] = []
    g5_errors: list[str] = []
    g6_unsafe: dict[str, dict[str, Any]] = {}
    g6_tier_b: dict[str, dict[str, Any]] = {}
    g7_errors: list[str] = []

    total_entries = 0
    non_cjk_locked = 0
    cjk_checked = 0
    multi_sentence_retained = 0
    newline_period_retained = 0

    for display_key, rule_stem, gxt_path, oxt_path, orig_map, en_map in items:
        if not gxt_path.is_file():
            g1_errors.append(f"Missing gxt2: {gxt_path}")
            continue
        if oxt_path is not None and not oxt_path.is_file():
            g1_errors.append(f"Missing oxt: {oxt_path}")
            continue

        raw_bytes = gxt_path.read_bytes()
        gxt_map = read_gxt2_file(gxt_path)
        _verify_gxt2_order(raw_bytes, display_key, g1_errors)

        if oxt_path is not None:
            _, oxt_map = read_oxt(oxt_path)
            if gxt_map != oxt_map:
                g1_errors.append(f"{display_key} gxt2 vs oxt content mismatch")
                continue

        if set(gxt_map.keys()) != set(orig_map.keys()):
            g1_errors.append(f"{display_key} hash set mismatch ({len(gxt_map)} vs {len(orig_map)})")
            continue

        for h, orig in orig_map.items():
            total_entries += 1
            hk = gxt_map[h]
            en = en_map.get(h, "")

            for ch in hk:
                if REAL_FONT_CP is not None:
                    if ord(ch) > 0x7F and ord(ch) not in REAL_FONT_CP and ch not in orig and ord(ch) != 0xB5:
                        rec = g6_unsafe.setdefault(
                            ch, {"char": ch, "codepoint": f"U+{ord(ch):04X}", "count": 0, "samples": []}
                        )
                        rec["count"] += 1
                        if len(rec["samples"]) < 3:
                            rec["samples"].append({"file": display_key, "hash": f"0x{h:08X}", "hk": hk[:100]})
                    continue
                if ch not in tier_a_chars:
                    if is_big5_l1(ch):
                        rec = g6_tier_b.setdefault(
                            ch, {"char": ch, "codepoint": f"U+{ord(ch):04X}", "big5": ch.encode("big5").hex().upper(), "count": 0, "samples": []}
                        )
                        rec["count"] += 1
                        if len(rec["samples"]) < 3:
                            rec["samples"].append({"file": display_key, "hash": f"0x{h:08X}", "hk": hk[:100]})
                    else:
                        rec = g6_unsafe.setdefault(
                            ch, {"char": ch, "codepoint": f"U+{ord(ch):04X}", "count": 0, "samples": []}
                        )
                        rec["count"] += 1
                        if len(rec["samples"]) < 3:
                            rec["samples"].append({"file": display_key, "hash": f"0x{h:08X}", "hk": hk[:100]})

            if not is_cjk(orig):
                if hk != orig:
                    g2_errors.append(f"{display_key} 0x{h:08X}: non-CJK modified ({orig!r} -> {hk!r})")
                else:
                    non_cjk_locked += 1
                continue

            cjk_checked += 1

            if Counter(TILDE_RE.findall(hk)) != Counter(TILDE_RE.findall(orig)):
                g3_errors.append(f"{display_key} 0x{h:08X}: tilde tag mismatch")
            if Counter(ANGLE_RE.findall(hk)) != Counter(ANGLE_RE.findall(orig)):
                g3_errors.append(f"{display_key} 0x{h:08X}: angle tag mismatch")
            mu_orig = orig.count("\u00b5")
            mu_hk = hk.count("\u00b5")
            if mu_hk != mu_orig and (rule_stem, h) not in allow_mu_override:
                lp_cnt = orig.count("LP\u00b5大大") + orig.count("LP\u00b5大")
                if not (lp_cnt > 0 and 0 < (mu_orig - mu_hk) <= lp_cnt):
                    g3_errors.append(f"{display_key} 0x{h:08X}: micro-sign count {mu_orig} -> {mu_hk}")

            if has_trailing_period(hk):
                g4_errors.append(f"{display_key} 0x{h:08X}: trailing period remains: {hk[-30:]!r}")
            if "。" in hk:
                multi_sentence_retained += 1
                if "~n~" in hk:
                    newline_period_retained += 1

            unprot = strip_protected(hk)
            sc_hits = [ch for ch in unprot if ch in FORBIDDEN_SC_CHARS]
            if sc_hits:
                g5_errors.append(f"{display_key} 0x{h:08X}: SC residue {sc_hits} in {hk[:80]!r}")
            cant_hits = [ch for ch in unprot if ch in FORBIDDEN_CANTONESE_CHARS]
            if cant_hits:
                g5_errors.append(f"{display_key} 0x{h:08X}: Cantonese char {cant_hits} in {hk[:80]!r}")
            for tw_term in FORBIDDEN_TW_TERMS:
                check_text = unprot.replace("扶手電梯", "") if tw_term == "電梯" else unprot
                if tw_term in check_text:
                    g5_errors.append(f"{display_key} 0x{h:08X}: uncleaned TW term {tw_term!r} in {hk[:80]!r}")
            if "控制器" in unprot and GAMEPAD_EN_RE.search(en):
                g5_errors.append(f"{display_key} 0x{h:08X}: uncleaned gamepad 控制器 in {hk[:80]!r}")

            for w in ("著作", "顯著", "原著", "名著", "土著", "執著"):
                if w == "名著" and "名著陸" in orig:
                    continue
                if w in orig and w.replace("著", "着") in hk:
                    g7_errors.append(f"{display_key} 0x{h:08X}: protected word {w} wrongly converted")
            if "著名" in orig and "穿著名" not in orig and "著名" not in hk and "着名" in hk:
                g7_errors.append(f"{display_key} 0x{h:08X}: 著名 wrongly converted to 着名")
            if "電單車" in hk and any(p + "電單車" in hk for p in ("很", "超", "太", "那麼", "真", "有夠")):
                g7_errors.append(f"{display_key} 0x{h:08X}: slang 機車 wrongly converted to 電單車")
            if en.strip().lower() == "jasmine" and "莫莉" in hk:
                g7_errors.append(f"{display_key} 0x{h:08X}: Jasmine wrongly turned into 莫莉")
            if WORLD_CONTROLLER_RE.search(orig) and "手掣" in hk:
                g7_errors.append(f"{display_key} 0x{h:08X}: non-gamepad controller wrongly converted to 手掣 in {hk[:80]!r}")

    gates = [
        ("Gate 1 (GXT2/OXT structure & parity)", g1_errors),
        ("Gate 2 (Non-CJK metadata locked)", g2_errors),
        ("Gate 3 (Control codes & micro-space conservation)", g3_errors),
        ("Gate 4 (Trailing period removed)", g4_errors),
        ("Gate 5 (Zero SC/Cantonese/target-TW residue)", g5_errors),
        ("Gate 6 (Glyph safety: real MHeiHK-Bold font table)", [f"{k}: {v['count']}" for k, v in g6_unsafe.items()]),
        ("Gate 7 (Protected words integrity)", g7_errors),
    ]

    failed = any(bool(errs) for _, errs in gates)
    print(
        f"Verified {len(items)} files, {total_entries} entries "
        f"(CJK={cjk_checked}, non-CJK locked={non_cjk_locked}, "
        f"internal periods retained={multi_sentence_retained}, newline-internal={newline_period_retained})"
    )
    for name, errs in gates:
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"  [{status}] {name}")
        for e in errs[:15]:
            print(f"    - {e}")

    print(
        f"Glyph audit: Tier B Big5-L1 introduced chars ({len(g6_tier_b)}): "
        + ", ".join(f"{k}({v['count']})" for k, v in g6_tier_b.items())
    )

    report = {
        "files_verified": len(items),
        "total_entries": total_entries,
        "cjk_checked": cjk_checked,
        "non_cjk_locked": non_cjk_locked,
        "internal_periods_retained": multi_sentence_retained,
        "newline_period_retained": newline_period_retained,
        "all_passed": not failed,
        "gates": {
            name: {"passed": len(errs) == 0, "error_count": len(errs), "sample_errors": errs[:50]}
            for name, errs in gates
        },
        "glyph_audit": {
            "tier_a_official_char_count": len(tier_a_chars),
            "tier_b_big5_l1_new_chars_count": len(g6_tier_b),
            "tier_b_big5_l1_details": list(g6_tier_b.values()),
            "unsafe_outside_tier_a_and_big5_l1_count": len(g6_unsafe),
            "unsafe_details": list(g6_unsafe.values()),
        },
    }
    return (not failed), report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="7-Gate automated QA verifier for GTA V zh-HK")
    parser.add_argument("--orig-dir", type=Path, help="Original extracted chinese .gxt2 directory")
    parser.add_argument("--out-dir", type=Path, help="Localized output .gxt2 directory")
    parser.add_argument("--en-dir", type=Path, help="Optional matching american .gxt2 directory")
    parser.add_argument("--ledger-out", type=Path, help="Optional JSON QA report path")
    args = parser.parse_args(argv)

    glyph_inv = json.loads((DATA_DIR / "glyph_inventory.json").read_text(encoding="utf-8"))
    tier_a_chars = set(glyph_inv["all_official_chars_sorted"])
    overrides_cfg = json.loads((CONFIG_DIR / "overrides_manual.json").read_text(encoding="utf-8"))
    allow_mu_override = {
        (Path(e["file"]).stem.lower(), int(e["hash"], 16) & 0xFFFFFFFF)
        for e in overrides_cfg["entries"]
        if e.get("allow_mu_change", False)
    }

    if args.orig_dir or args.out_dir:
        if not (args.orig_dir and args.out_dir):
            parser.error("Both --orig-dir and --out-dir are required together")
        orig_files = sorted(args.orig_dir.rglob("*.gxt2"))
        if not orig_files:
            raise ValueError(f"No .gxt2 files found in {args.orig_dir}")

        orig_dir_chars: set[str] = set()
        items = []
        for p in orig_files:
            rel = p.relative_to(args.orig_dir)
            orig_map = read_gxt2_file(p)
            for txt in orig_map.values():
                orig_dir_chars.update(txt)
            en_map: dict[int, str] = {}
            en_cand = _resolve_en_candidate(args.en_dir, rel, p.name)
            if en_cand is not None:
                en_map = read_gxt2_file(en_cand)
            items.append((rel.as_posix(), p.stem.lower(), args.out_dir / rel, None, orig_map, en_map))

        combined_tier_a = tier_a_chars | orig_dir_chars
        passed, report = verify_file_maps(items, combined_tier_a, allow_mu_override)
        report["glyph_audit"]["official_chars_in_orig_dir_count"] = len(orig_dir_chars)
        if args.ledger_out is not None:
            args.ledger_out.parent.mkdir(parents=True, exist_ok=True)
            args.ledger_out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return 0 if passed else 1

    base_tw, base_en = load_baseline()
    stems = sorted(base_tw.keys())
    assert len(stems) == 609, f"Expected 609 stems, got {len(stems)}"
    items = [
        (
            f"{stem}.gxt2",
            stem.lower(),
            GXT2_OUT / f"{stem}.gxt2",
            OXT_OUT / f"{stem}.oxt",
            base_tw[stem],
            base_en[stem],
        )
        for stem in stems
    ]
    passed, report = verify_file_maps(items, tier_a_chars, allow_mu_override)
    (LEDGER_DIR / "glyph_audit.json").write_text(
        json.dumps(report["glyph_audit"], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
