#!/usr/bin/env python3
"""One-off v0.2.1 transform: font-safe rollback (着->著), 您->你, deeper HK names.

Applies to config/overrides_manual.json and config/overrides_full_corpus.json
(hk text only, outside protected spans). Also validates glossary targets against
data/real_font_glyphs.json.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from localize import split_protected_spans  # noqa: E402

FONT = json.loads((ROOT / "data" / "real_font_glyphs.json").read_text(encoding="utf-8"))
FONT_CP = set(FONT["codepoints"])

# (regex, replacement) applied in order to unprotected text of overrides.
NAME_SUBS: list[tuple[str, str]] = [
    (r"菲臘斯產業", "菲臘斯實業"),
    (r"菲利普產業", "菲臘斯實業"),
    (r"高爾夫俱樂部", "高爾夫球會"),
    (r"遊艇俱樂部", "遊艇會"),
    (r"脫衣舞俱樂部", "脫衣舞夜店"),
    (r"俱樂部", "會所"),
    (r"富蘭克林", "法蘭克林"),
    (r"傑克森", "積遜"),
    (r"佛斯特", "福斯特"),
    (r"艾佛瑞", "艾弗里"),
    (r"哈黎思", "哈里斯"),
    (r"辛西亞", "仙蒂亞"),
    (r"布瑞吉爾", "布里吉爾"),
    (r"崔克斯", "特里克斯"),
    (r"朗恩", "朗"),
    (r"查德", "查特"),
    (r"(?<!艾)(?<!亞)瑞克", "歷克"),
]
OTHER_SUBS: list[tuple[str, str]] = [
    (r"您", "你"),
    (r"着", "著"),
]


def transform_text(text: str) -> str:
    out = []
    for is_prot, chunk in split_protected_spans(text):
        if not is_prot:
            for pat, rep in NAME_SUBS + OTHER_SUBS:
                chunk = re.sub(pat, rep, chunk)
        out.append(chunk)
    return "".join(out)


def check_targets() -> None:
    bad = []
    for pat, rep in NAME_SUBS + OTHER_SUBS:
        for ch in rep:
            if ord(ch) not in FONT_CP:
                bad.append((pat, rep, ch))
    if bad:
        raise SystemExit(f"Target chars missing from real font: {bad}")


def main() -> int:
    check_targets()
    changed = {}
    for name, key in (("overrides_manual.json", "entries"), ("overrides_full_corpus.json", "entries")):
        path = ROOT / "config" / name
        cfg = json.loads(path.read_text(encoding="utf-8"))
        n = 0
        if isinstance(cfg[key], dict):
            items = cfg[key].values()
        else:
            items = cfg[key]
        for item in items:
            new = transform_text(item["hk"])
            if new != item["hk"]:
                item["hk"] = new
                n += 1
        path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        changed[name] = n
    print("overrides changed:", changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
