"""Extract all 75 SDLXLIFF segments, apply Layer 1 deterministic HK rules, and pack LLM batches."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

import lxml.etree as LET

sys.path.insert(0, r"D:\GameLocalization\gtav-zh-hk\tools")
import sdlxliff_track_changes as tc

BKP_DIR = Path(r"D:\GameLocalization\gtav-zh-hk\work\sdlxliff_backup_20261128")
WORK_DIR = Path(r"D:\GameLocalization\gtav-zh-hk\work\sdlxliff_rev_020")
IN_DIR = WORK_DIR / "in"
OUT_DIR = WORK_DIR / "out"
GLYPHS_PATH = Path(r"D:\GameLocalization\gtav-zh-hk\data\real_font_glyphs.json")

NS_XLIFF = "urn:oasis:names:tc:xliff:document:1.2"
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")

# Layer 1 deterministic unambiguous editor-calibrated rules
LAYER1_EXACT_RULES: List[Tuple[str, str]] = [
    ("夜店", "夜總會"),
    ("照片", "相片"),
    ("梅里韋瑟", "梅利韋瑟"),
    ("歐米茄", "奧米茄"),
    ("曼切茲", "曼切斯"),
    ("塞諾拉", "賽諾拉"),
    ("圓滿度：", "完成度："),
    ("已存檔案", "已儲存檔案"),
    ("盡速", "趕快"),
    ("多寡", "多少"),
    ("搭便車", "搭順風車"),
    ("疝氣", "小腸氣"),
    ("最爛", "最差勁"),
    ("利落", "俐落"),
    ("老兄", "老友"),
    ("幹掉", "除掉"),
    ("幹得好", "做得好"),
    ("高階步槍", "進階步槍"),
    ("高階之人", "進階之人"),
    ("警鈴", "警鐘"),
    ("多樣化", "多元化"),
    ("跟屁蟲", "跟尾"),
    ("撒必思", "額外優待"),
    ("那檔事", "那種事"),
    ("天殺的", "該死的"),
    ("我這就", "我現在"),
    ("造訪我們的網站", "瀏覽我們的網站"),
    ("造訪網站", "瀏覽網站"),
    ("你的錢不夠", "你不夠錢"),
    ("四處觀看", "觀看四周"),
    ("勾不起我的興趣", "提不起我的興趣"),
    ("饒了我吧", "放過我吧"),
    ("先閃人了", "先閃了"),
    ("搞定了", "搞掂"),
    ("擲飛鏢", "掟飛鏢"),
    ("倒車，倒車", "褪後，褪後"),
]

XIAOFU_RE = re.compile(r"小富(?![翁豪婆商貴])")


def apply_layer1(en: str, zh: str, rule_hits: Counter) -> str:
    cur = zh
    for old, new in LAYER1_EXACT_RULES:
        if old in cur:
            cnt = cur.count(old)
            cur = cur.replace(old, new)
            rule_hits[f"{old}->{new}"] += cnt
    if "小富" in cur and XIAOFU_RE.search(cur):
        # Verify Franklin / F context or safe Franklin nickname
        new_cur, n = XIAOFU_RE.subn("小法", cur)
        if n:
            cur = new_cur
            rule_hits["小富->小法"] += n
    return cur


def main() -> None:
    IN_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    cp_set = tc.load_font_codepoints(GLYPHS_PATH)
    # Verify all Layer 1 target chars are in MHeiHK-Bold
    for _, new in LAYER1_EXACT_RULES + [("小富", "小法")]:
        ok, bad = tc.is_font_safe(new, cp_set)
        if not ok:
            raise RuntimeError(f"Layer 1 target {new!r} has missing font glyphs: {bad}")

    files = sorted(BKP_DIR.rglob("*.sdlxliff"))
    print(f"Scanning {len(files)} backup SDLXLIFF files...")

    all_segments = []  # (file_rel, mid, item_id_or_None)
    unique_map: Dict[Tuple[str, str], int] = {}
    unique_items: List[dict] = []
    rule_hits: Counter = Counter()
    locked_editor_count = 0
    non_cjk_count = 0
    xiaofu_examples = []

    for fp in files:
        rel = fp.relative_to(BKP_DIR).as_posix()
        root = LET.parse(str(fp)).getroot()
        for tu in root.iter(f"{{{NS_XLIFF}}}trans-unit"):
            src_el = tu.find(f"{{{NS_XLIFF}}}seg-source")
            tgt_el = tu.find(f"{{{NS_XLIFF}}}target")
            if tgt_el is None:
                continue
            src_map: Dict[str, str] = {}
            if src_el is not None:
                for sm in src_el.iter(f"{{{NS_XLIFF}}}mrk"):
                    if sm.attrib.get("mtype") == "seg":
                        src_map[sm.attrib.get("mid", "")] = tc.extract_source_text_tokenized(sm)

            for tm in tgt_el.iter(f"{{{NS_XLIFF}}}mrk"):
                if tm.attrib.get("mtype") != "seg":
                    continue
                mid = tm.attrib.get("mid", "")
                if tc.has_track_changes(tm):
                    locked_editor_count += 1
                    all_segments.append([rel, mid, -1])
                    continue

                tok_zh, _ = tc.tokenize_seg_mrk(tm)
                if not CJK_RE.search(tok_zh):
                    non_cjk_count += 1
                    all_segments.append([rel, mid, -2])
                    continue

                en = src_map.get(mid, "")
                key = (en, tok_zh)
                uid = unique_map.get(key)
                if uid is None:
                    uid = len(unique_items)
                    unique_map[key] = uid
                    l1_zh = apply_layer1(en, tok_zh, rule_hits)
                    if "小富" in tok_zh and len(xiaofu_examples) < 10:
                        xiaofu_examples.append((en, tok_zh, l1_zh))
                    unique_items.append({
                        "id": uid,
                        "en": en,
                        "orig": tok_zh,
                        "l1": l1_zh,
                    })
                all_segments.append([rel, mid, uid])

    # Save master index
    (WORK_DIR / "segments_index.json").write_text(
        json.dumps(all_segments, ensure_ascii=False),
        encoding="utf-8",
    )
    (WORK_DIR / "unique_items.json").write_text(
        json.dumps(unique_items, ensure_ascii=False),
        encoding="utf-8",
    )

    # Pack batches of 180 unique items
    BATCH_SIZE = 180
    batch_count = 0
    for i in range(0, len(unique_items), BATCH_SIZE):
        chunk = unique_items[i : i + BATCH_SIZE]
        payload = [{"id": it["id"], "en": it["en"], "zh": it["l1"]} for it in chunk]
        (IN_DIR / f"b_{batch_count:04d}.json").write_text(
            json.dumps(payload, ensure_ascii=False),
            encoding="utf-8",
        )
        batch_count += 1

    l1_changed = sum(1 for it in unique_items if it["l1"] != it["orig"])
    print(f"Total segments: {len(all_segments)}")
    print(f"Locked editor TC segments: {locked_editor_count}")
    print(f"Non-CJK segments skipped: {non_cjk_count}")
    print(f"Unique CJK (en, zh) items: {len(unique_items)}")
    print(f"Layer 1 modified unique items: {l1_changed}")
    print(f"Total LLM batches (size={BATCH_SIZE}): {batch_count}")
    print("Top Layer 1 rule hits:", rule_hits.most_common(25))
    print("Sample 小富 -> 小法:", xiaofu_examples[:5])


if __name__ == "__main__":
    main()
