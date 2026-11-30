#!/usr/bin/env python3
"""Export GTA V Enhanced 0.20 (en-US -> zh-HK) corpus to Trados-ready XLIFF 1.2."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import read_gxt2_file  # noqa: E402
from localize import _resolve_en_candidate, is_cjk  # noqa: E402

INLINE_TAG_RE = re.compile(r"(~[^~\r\n]+~|<[^>\r\n]+>)")
CORE3_PREFIXES = ("update_update2__", "update_update__", "x64b__")


def xml_text(s: str) -> str:
    return escape(s).replace("\r", "&#13;")


def xml_attr(s: str) -> str:
    return escape(s, {'"': "&quot;", "'": "&apos;"}).replace("\r", "&#13;").replace("\n", "&#10;")


def format_inline_xliff(text: str) -> str:
    """Wrap ~...~ and <...> control tags in XLIFF <ph id='N'>...</ph> placeholders."""
    parts = INLINE_TAG_RE.split(text)
    out: list[str] = []
    ph_id = 1
    for idx, chunk in enumerate(parts):
        if not chunk:
            continue
        if idx % 2 == 1:
            out.append(f'<ph id="{ph_id}">{xml_text(chunk)}</ph>')
            ph_id += 1
        else:
            out.append(xml_text(chunk))
    return "".join(out)


def render_trans_unit(item: dict, sem_entry: dict | None) -> str:
    uid = xml_attr(item["key"])
    resname = xml_attr(f"{item['file']}|{item['hash']}")
    src = format_inline_xliff(item["en"])
    tgt = format_inline_xliff(item["cur_hk"])
    notes = [f'        <note from="orig_tw">{xml_text(item["orig_tw"])}</note>']
    if sem_entry is not None:
        et = sem_entry.get("error_type", "")
        ev = sem_entry.get("evidence", "")
        notes.append(f'        <note from="semantic_fix">[{xml_text(et)}] {xml_text(ev)}</note>')
    notes_block = "\n".join(notes)
    return (
        f'      <trans-unit id="{uid}" resname="{resname}">\n'
        f'        <source xml:space="preserve">{src}</source>\n'
        f'        <target state="translated" xml:space="preserve">{tgt}</target>\n'
        f"{notes_block}\n"
        f"      </trans-unit>\n"
    )


def write_xliff(out_path: Path, sections: list[tuple[str, list[dict]]], sem_entries: dict[str, dict]) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        fh.write('<xliff version="1.2" xmlns="urn:oasis:names:tc:xliff:document:1.2">\n')
        for sec_name, items in sections:
            fh.write(
                f'  <file original="{xml_attr(sec_name)}" source-language="en-US" '
                f'target-language="zh-HK" datatype="plaintext">\n'
            )
            fh.write("    <body>\n")
            for it in items:
                fh.write(render_trans_unit(it, sem_entries.get(it["key"])))
                count += 1
            fh.write("    </body>\n")
            fh.write("  </file>\n")
        fh.write("</xliff>\n")
    return count


def collect_sections(orig_dir: Path, en_dir: Path, loc_dir: Path) -> tuple[list[dict], list[dict], list[dict]]:
    core3_global: dict[str, dict] = {}
    core3_story: dict[str, dict] = {}
    dlc_online: dict[str, dict] = {}
    seen_core3: set[str] = set()

    files = sorted(orig_dir.rglob("*.gxt2"))
    # Deterministic order: Core 3 global.gxt2 first, other Core 3, then DLC
    def sort_key(p: Path) -> tuple[int, int, str]:
        rel = p.relative_to(orig_dir).as_posix()
        is_c3 = 0 if rel.startswith(CORE3_PREFIXES) else 1
        is_glob = 0 if p.name.lower() == "global.gxt2" else 1
        return (is_c3, is_glob, rel)

    for p in sorted(files, key=sort_key):
        rel = p.relative_to(orig_dir)
        is_core3 = rel.as_posix().startswith(CORE3_PREFIXES)
        om = read_gxt2_file(p)
        lm = read_gxt2_file(loc_dir / rel)
        ec = _resolve_en_candidate(en_dir, rel, p.name)
        em = read_gxt2_file(ec) if ec else {}

        for h in sorted(om.keys()):
            orig_tw = om[h]
            if not is_cjk(orig_tw):
                continue
            en_txt = em.get(h, "").strip()
            if not en_txt:
                continue
            key = hashlib.sha256((orig_tw + "\0" + en_txt).encode("utf-8")).hexdigest()
            rec = {
                "key": key,
                "file": p.name,
                "hash": f"0x{h:08X}",
                "en": en_txt,
                "orig_tw": orig_tw,
                "cur_hk": lm[h],
            }
            if is_core3:
                if key not in seen_core3:
                    seen_core3.add(key)
                    if p.name.lower() == "global.gxt2":
                        core3_global[key] = rec
                    else:
                        core3_story[key] = rec
            else:
                if key not in seen_core3 and key not in dlc_online:
                    dlc_online[key] = rec

    return list(core3_global.values()), list(core3_story.values()), list(dlc_online.values())


def write_chunked_xliff(
    out_dir: Path,
    prefix: str,
    sec_label: str,
    items: list[dict],
    sem_entries: dict[str, dict],
    max_per_file: int,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob(f"{prefix}_*.xliff"):
        old.unlink()
    n_files = (len(items) + max_per_file - 1) // max_per_file if items else 0
    max_bytes = 0
    for idx in range(n_files):
        part = items[idx * max_per_file : (idx + 1) * max_per_file]
        fn = out_dir / f"{prefix}_{idx + 1:02d}.xliff"
        write_xliff(fn, [(f"{sec_label}_part{idx + 1:02d}", part)], sem_entries)
        sz = fn.stat().st_size
        if sz > max_bytes:
            max_bytes = sz
    return {"files": n_files, "segments": len(items), "max_bytes": max_bytes}


def main() -> int:
    parser = argparse.ArgumentParser(description="Export 0.20 full EN-ZH corpus to XLIFF 1.2")
    parser.add_argument("--orig-dir", type=Path, default=ROOT / "work" / "enhanced_1158_16" / "extracted" / "chinese")
    parser.add_argument("--en-dir", type=Path, default=ROOT / "work" / "enhanced_1158_16" / "extracted" / "american")
    parser.add_argument("--loc-dir", type=Path, default=ROOT / "work" / "enhanced_1158_16" / "localized")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "work" / "xliff_020")
    parser.add_argument("--max-per-file", type=int, default=3000)
    args = parser.parse_args()

    sem_path = ROOT / "config" / "overrides_semantic.json"
    sem_entries: dict[str, dict] = {}
    if sem_path.is_file():
        sem_entries = json.loads(sem_path.read_text(encoding="utf-8")).get("entries", {})

    c3_global, c3_story, dlc_online = collect_sections(args.orig_dir, args.en_dir, args.loc_dir)
    mid = (len(c3_story) + 1) // 2
    sem_only = [it for it in (c3_global + c3_story + dlc_online) if it["key"] in sem_entries]

    full_path = args.out_dir / "GTAV-Enhanced-0.20-FULL-enUS-zhHK.xliff"
    n_full = write_xliff(
        full_path,
        [
            ("Core3_Global_UI", c3_global),
            ("Core3_Story_Missions", c3_story),
            ("DLC_Online", dlc_online),
        ],
        sem_entries,
    )

    split_dir = args.out_dir / "split"
    n_00 = write_xliff(split_dir / "00_Semantic_Fixes_Only_5315.xliff", [("Semantic_Fixes_0.20", sem_only)], sem_entries)
    n_01 = write_xliff(split_dir / "01_Core3_Global_UI.xliff", [("Core3_Global_UI", c3_global)], sem_entries)
    n_02 = write_xliff(split_dir / "02_Core3_Story_Missions_Part1.xliff", [("Core3_Story_Missions_Part1", c3_story[:mid])], sem_entries)
    n_03 = write_xliff(split_dir / "03_Core3_Story_Missions_Part2.xliff", [("Core3_Story_Missions_Part2", c3_story[mid:])], sem_entries)
    n_04 = write_xliff(split_dir / "04_DLC_Online.xliff", [("DLC_Online", dlc_online)], sem_entries)

    small_dir = args.out_dir / "trados_small"
    s0 = write_chunked_xliff(small_dir / "00_Semantic_Fixes", "sem", "Semantic_Fixes", sem_only, sem_entries, args.max_per_file)
    s1 = write_chunked_xliff(small_dir / "01_Core3_Global_UI", "ui", "Core3_Global_UI", c3_global, sem_entries, args.max_per_file)
    s2 = write_chunked_xliff(small_dir / "02_Core3_Story_Missions", "story", "Core3_Story_Missions", c3_story, sem_entries, args.max_per_file)
    s3 = write_chunked_xliff(small_dir / "03_DLC_Online", "dlc", "DLC_Online", dlc_online, sem_entries, args.max_per_file)

    idx_lines = [
        f"# GTA V Enhanced 0.20 Trados 小檔分拆索引（每檔最多 {args.max_per_file} 條）\n",
        "| 資料夾 | 檔案數 | 總句段數 | 最大單檔大小 |",
        "| :--- | ---: | ---: | ---: |",
        f"| `00_Semantic_Fixes/` (`sem_01..{s0['files']:02d}.xliff`) | {s0['files']} | {s0['segments']:,} | {s0['max_bytes'] / 1e6:.2f} MB |",
        f"| `01_Core3_Global_UI/` (`ui_01..{s1['files']:02d}.xliff`) | {s1['files']} | {s1['segments']:,} | {s1['max_bytes'] / 1e6:.2f} MB |",
        f"| `02_Core3_Story_Missions/` (`story_01..{s2['files']:02d}.xliff`) | {s2['files']} | {s2['segments']:,} | {s2['max_bytes'] / 1e6:.2f} MB |",
        f"| `03_DLC_Online/` (`dlc_01..{s3['files']:02d}.xliff`) | {s3['files']} | {s3['segments']:,} | {s3['max_bytes'] / 1e6:.2f} MB |",
    ]
    (small_dir / "INDEX.md").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "full": {"path": str(full_path), "segments": n_full, "bytes": full_path.stat().st_size},
        "trados_small": {"00_Semantic_Fixes": s0, "01_Core3_Global_UI": s1, "02_Core3_Story_Missions": s2, "03_DLC_Online": s3},
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
