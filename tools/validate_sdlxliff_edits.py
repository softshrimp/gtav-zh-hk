"""Validate LLM + Layer 1 edits, apply Track Changes to all 75 SDLXLIFFs, and audit 100%."""

from __future__ import annotations

import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, r"D:\GameLocalization\gtav-zh-hk\tools")
import sdlxliff_track_changes as tc

BKP_DIR = Path(r"D:\GameLocalization\gtav-zh-hk\work\sdlxliff_backup_20261128")
TARGET_DIR = Path(r"C:\Users\y.sunnylai\OneDrive\桌面\20261124 BL2_AIAAMX_008 WIN 23 Nov 2026\Working\GTA 5 ALL\zh-HK")
WORK_DIR = Path(r"D:\GameLocalization\gtav-zh-hk\work\sdlxliff_rev_020")
OUT_DIR = WORK_DIR / "out"
GLYPHS_PATH = Path(r"D:\GameLocalization\gtav-zh-hk\data\real_font_glyphs.json")

TOKEN_RE = re.compile(r"⟦(\d+)⟧")
FORBIDDEN_SUBSTRS = [
    "您", "着", "枱", "嘅", "咗", "啲", "嘢", "啱", "嚟",
    "他媽的", "媽的", "去你的", "杜利華", "老杜", "<u>", "</u>",
]


def tokens_of(s: str) -> List[str]:
    return TOKEN_RE.findall(s)


def validate_candidate(orig: str, cand: str, cp_set: set[int]) -> tuple[bool, str, str]:
    """Return (is_valid, normalized_cand, reject_reason)."""
    c = cand
    # Auto-normalize accidental trailing full-stop if orig didn't end with one
    if c.endswith("。") and not orig.endswith("。"):
        c = c[:-1]
    # Auto-normalize accidental 枱 -> 檯, 着 -> 著
    c = c.replace("枱", "檯").replace("着", "著")

    if c == orig:
        return True, orig, ""

    if tokens_of(c) != tokens_of(orig):
        return False, orig, "token_mismatch"

    if c.count("µ") != orig.count("µ"):
        return False, orig, "mu_mismatch"

    for bad in FORBIDDEN_SUBSTRS:
        if bad in c and bad not in orig:
            return False, orig, f"forbidden:{bad}"

    ok_font, bad_chars = tc.is_font_safe(c, cp_set)
    if not ok_font:
        # Only reject if NEW missing glyphs were introduced
        orig_bad = set(tc.is_font_safe(orig, cp_set)[1])
        new_bad = [b for b in bad_chars if b not in orig_bad]
        if new_bad:
            return False, orig, f"missing_glyphs:{','.join(new_bad)}"

    if len(orig) > 8 and len(c) < 0.35 * len(orig):
        return False, orig, "too_short"
    if len(c) > 2.2 * len(orig) + 12:
        return False, orig, "too_long"

    return True, c, ""


def main() -> None:
    cp_set = tc.load_font_codepoints(GLYPHS_PATH)
    unique_items: List[dict] = json.loads((WORK_DIR / "unique_items.json").read_text(encoding="utf-8"))
    all_segments: List[list] = json.loads((WORK_DIR / "segments_index.json").read_text(encoding="utf-8"))

    # Collect LLM edits
    llm_edits: Dict[int, str] = {}
    batch_files = sorted(OUT_DIR.glob("b_*.json"))
    for bf in batch_files:
        data = json.loads(bf.read_text(encoding="utf-8"))
        for e in data.get("edits", []):
            llm_edits[int(e["id"])] = str(e["t"])

    print(f"Loaded {len(batch_files)} batch output files, {len(llm_edits)} raw LLM edits.")

    # Resolve final text per unique item
    final_by_uid: Dict[int, str] = {}
    reject_stats: Counter = Counter()
    samples: List[dict] = []
    l1_only_cnt = 0
    l2_cnt = 0

    for it in unique_items:
        uid = it["id"]
        orig = it["orig"]
        l1 = it["l1"]
        cand = llm_edits.get(uid, l1)
        ok, norm_c, reason = validate_candidate(orig, cand, cp_set)
        if not ok:
            reject_stats[reason] += 1
            # Fallback to l1 if valid
            ok_l1, norm_l1, _ = validate_candidate(orig, l1, cp_set)
            final_text = norm_l1 if ok_l1 else orig
        else:
            final_text = norm_c

        if final_text != orig:
            final_by_uid[uid] = final_text
            if uid in llm_edits and final_text != l1:
                l2_cnt += 1
            else:
                l1_only_cnt += 1
            if len(samples) < 30 and orig != final_text:
                samples.append({"en": it["en"], "orig": orig, "new": final_text})

    print(f"Unique items modified: {len(final_by_uid)} (Layer1={l1_only_cnt}, Layer2={l2_cnt})")
    print("Rejected LLM edits fallback:", dict(reject_stats))

    # Group edits by file -> mid -> final_tokenized
    edits_by_file: Dict[str, Dict[str, str]] = defaultdict(dict)
    for rel, mid, uid in all_segments:
        if uid >= 0 and uid in final_by_uid:
            edits_by_file[rel][mid] = final_by_uid[uid]

    # Apply Track Changes to all 75 files and audit each one
    ts = datetime.datetime.now().strftime("%m/%d/%Y %H:%M:%S")
    bkp_files = sorted(BKP_DIR.rglob("*.sdlxliff"))
    audit_files = []
    total_applied = 0
    total_editor_preserved = 0
    total_ag_tc = 0
    all_ok = True

    for bkp_fp in bkp_files:
        rel = bkp_fp.relative_to(BKP_DIR).as_posix()
        dst_fp = TARGET_DIR / rel
        file_edits = edits_by_file.get(rel, {})
        applied = tc.apply_edits_to_file(bkp_fp, dst_fp, file_edits, author="Antigravity", timestamp=ts)
        audit = tc.verify_file(bkp_fp, dst_fp, cp_set=cp_set)
        total_applied += applied
        total_editor_preserved += audit.get("editor_tc_preserved", 0)
        total_ag_tc += audit.get("antigravity_tc_segs", 0)
        if not audit["ok"]:
            all_ok = False
            print(f"AUDIT FAILED on {rel}: {audit}")
        audit_files.append({"rel": rel, "applied": applied, **audit})

    summary = {
        "all_ok": all_ok,
        "files_processed": len(bkp_files),
        "total_applied": total_applied,
        "total_editor_tc_preserved": total_editor_preserved,
        "total_antigravity_tc_segs": total_ag_tc,
        "unique_modified": len(final_by_uid),
        "layer1_modified": l1_only_cnt,
        "layer2_modified": l2_cnt,
        "reject_stats": dict(reject_stats),
        "samples": samples,
        "files": audit_files,
    }
    (WORK_DIR / "audit_75_files.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"DONE! all_ok={all_ok} files={len(bkp_files)} applied={total_applied} editor_preserved={total_editor_preserved} ag_tc={total_ag_tc}")


if __name__ == "__main__":
    main()
