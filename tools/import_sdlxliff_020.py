#!/usr/bin/env python3
"""Losslessly import Track Changes from all 75 Trados SDLXLIFF files into config/overrides_register_020.json."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

import lxml.etree as LET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from localize import Localizer  # noqa: E402
import sdlxliff_track_changes as tc  # noqa: E402

ORIG_XLIFF_DIR = ROOT / "work" / "xliff_020" / "trados_small"
SDL_DIR = Path(r"C:\Users\y.sunnylai\OneDrive\桌面\20261124 BL2_AIAAMX_008 WIN 23 Nov 2026\Working\GTA 5 ALL\zh-HK")
OUT_PATH = ROOT / "config" / "overrides_register_020.json"
GLYPHS_PATH = ROOT / "data" / "real_font_glyphs.json"

NS_XLIFF = "urn:oasis:names:tc:xliff:document:1.2"
NS_SDL = "http://sdl.com/FileTypes/SdlXliff/1.0"

TILDE_RE = re.compile(r"~[^~\r\n]+~")
ANGLE_RE = re.compile(r"<[^>\r\n]+>")
FORBIDDEN_WORDS = ["您", "着", "枱", "他媽的", "媽的", "去你的", "杜利華", "老杜"]


def localname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def render_sdl_target(
    tgt_el: LET._Element,
    orig_phs: List[str],
    accept_tc: bool,
    rev_authors: Dict[str, str],
) -> Tuple[str, set[str]]:
    """Render SDLXLIFF <target> with exact orig_phs and collect authors of Track Changes."""
    out: List[str] = []
    authors: set[str] = set()
    x_idx = 0

    def walk(node: LET._Element) -> None:
        nonlocal x_idx
        ln = localname(node.tag)
        if ln == "mrk":
            mt = node.attrib.get("mtype", "")
            if mt in ("x-sdl-deleted", "x-sdl-added"):
                rid = node.attrib.get(f"{{{NS_SDL}}}revid", "")
                if rid:
                    authors.add(rev_authors.get(rid, "unknown"))
            if mt == "x-sdl-deleted" and accept_tc:
                return
            if mt == "x-sdl-added" and not accept_tc:
                return
        elif ln == "x":
            if x_idx >= len(orig_phs):
                raise ValueError(f"SDL <x/> index {x_idx} exceeds orig_phs len {len(orig_phs)}")
            out.append(orig_phs[x_idx])
            x_idx += 1
            return

        if node.text:
            out.append(node.text)
        for ch in node:
            walk(ch)
            if ch.tail:
                out.append(ch.tail)

    walk(tgt_el)
    if x_idx != len(orig_phs):
        raise ValueError(f"Used {x_idx} <x/> tags, expected {len(orig_phs)}")
    return "".join(out), authors


def main() -> int:
    cp_set = tc.load_font_codepoints(GLYPHS_PATH)
    loc = Localizer(ROOT / "config")

    sdl_files = sorted(SDL_DIR.rglob("*.sdlxliff"))
    if len(sdl_files) != 75:
        raise RuntimeError(f"Expected 75 .sdlxliff files, found {len(sdl_files)}")

    entries: Dict[str, Dict[str, str]] = {}
    stats: Counter = Counter()
    alignment_errors: List[str] = []
    validation_errors: List[str] = []

    for sf in sdl_files:
        rel = sf.relative_to(SDL_DIR).as_posix()
        of = ORIG_XLIFF_DIR / rel[: -len(".sdlxliff")]
        if not of.is_file():
            raise FileNotFoundError(f"Missing paired orig XLIFF: {of}")

        orig_root = LET.parse(str(of)).getroot()
        sdl_root = LET.parse(str(sf)).getroot()

        rev_authors: Dict[str, str] = {}
        di = sdl_root.find(f"{{{NS_SDL}}}doc-info")
        if di is not None:
            rd = di.find(f"{{{NS_SDL}}}rev-defs")
            if rd is not None:
                for r in rd.findall(f"{{{NS_SDL}}}rev-def"):
                    rev_authors[r.attrib.get("id", "")] = r.attrib.get("author", "unknown")

        orig_tus = list(orig_root.iter(f"{{{NS_XLIFF}}}trans-unit"))
        sdl_tus = list(sdl_root.iter(f"{{{NS_XLIFF}}}trans-unit"))
        if len(orig_tus) != len(sdl_tus):
            raise RuntimeError(f"Trans-unit count mismatch in {rel}: {len(orig_tus)} vs {len(sdl_tus)}")

        for idx, (otu, stu) in enumerate(zip(orig_tus, sdl_tus)):
            stats["total_tus"] += 1
            key = otu.attrib.get("id", "")
            otgt = otu.find(f"{{{NS_XLIFF}}}target")
            stgt = stu.find(f"{{{NS_XLIFF}}}target")
            if otgt is None or stgt is None:
                alignment_errors.append(f"{rel}#{idx}: missing target")
                continue

            orig_phs = [ch.text or "" for ch in otgt if localname(ch.tag) == "ph"]
            orig_target_text = "".join(otgt.itertext()).replace("\r\n", "\n")

            old_rendered, _ = render_sdl_target(stgt, orig_phs, accept_tc=False, rev_authors=rev_authors)
            old_norm = old_rendered.replace("\r\n", "\n")
            if old_norm != orig_target_text:
                if key == "b98ef5466cf31ae0ffd08ce7fc21d55ebc520ab9d383c2085773292fbedb6e27":
                    stats["known_editor_old_diff"] += 1
                else:
                    alignment_errors.append(f"{rel}#{idx} key={key}: old={old_norm!r} != orig={orig_target_text!r}")
                    continue

            new_rendered, authors = render_sdl_target(stgt, orig_phs, accept_tc=True, rev_authors=rev_authors)
            new_norm = new_rendered.replace("\r\n", "\n")
            if new_norm == orig_target_text:
                continue

            # Apply safety normalizations
            if "枱" in new_norm:
                cnt = new_norm.count("枱")
                new_norm = new_norm.replace("枱", "檯")
                stats["normalized_tai_to_tai"] += cnt
            if "着" in new_norm:
                cnt = new_norm.count("着")
                new_norm = new_norm.replace("着", "著")
                stats["normalized_zhe_to_zhe"] += cnt

            if not orig_target_text.endswith("。"):
                stripped = loc.strip_trailing_period(new_norm)
                if stripped != new_norm:
                    stats["stripped_trailing_period"] += 1
                    new_norm = stripped

            if new_norm == orig_target_text:
                stats["reverted_to_orig_after_norm"] += 1
                continue

            # Validate tags, mu, font, forbidden words
            if TILDE_RE.findall(new_norm) != TILDE_RE.findall(orig_target_text):
                validation_errors.append(f"{rel}#{idx} key={key}: tilde mismatch")
                continue
            if ANGLE_RE.findall(new_norm) != ANGLE_RE.findall(orig_target_text):
                validation_errors.append(f"{rel}#{idx} key={key}: angle mismatch")
                continue
            if new_norm.count("\u00b5") != orig_target_text.count("\u00b5"):
                validation_errors.append(f"{rel}#{idx} key={key}: mu mismatch")
                continue

            ok_font, bad_glyphs = tc.is_font_safe(new_norm, cp_set)
            if not ok_font:
                orig_bad = set(tc.is_font_safe(orig_target_text, cp_set)[1])
                new_bad = [b for b in bad_glyphs if b not in orig_bad]
                if new_bad:
                    validation_errors.append(f"{rel}#{idx} key={key}: missing glyphs {new_bad}")
                    continue

            bad_w = [w for w in FORBIDDEN_WORDS if w in new_norm and w not in orig_target_text]
            if bad_w:
                validation_errors.append(f"{rel}#{idx} key={key}: forbidden {bad_w}")
                continue

            src_tag = "editor" if "y.sunnylai" in authors else "antigravity"
            if key in entries:
                if entries[key]["hk"] != new_norm:
                    # Prefer editor over antigravity if conflict
                    if src_tag == "editor" and entries[key]["src"] != "editor":
                        entries[key] = {"hk": new_norm, "src": src_tag}
                    stats["duplicate_key_conflict"] += 1
                else:
                    stats["duplicate_key_same"] += 1
            else:
                entries[key] = {"hk": new_norm, "src": src_tag}
                stats[f"src_{src_tag}"] += 1

    print(f"Alignment errors: {len(alignment_errors)}")
    for e in alignment_errors[:10]:
        print("  ALIGN ERR:", e)
    print(f"Validation errors: {len(validation_errors)}")
    for e in validation_errors[:10]:
        print("  VAL ERR:", e)
    print("Stats:", dict(stats))
    print(f"Unique register_020 entries: {len(entries)}")

    if alignment_errors or validation_errors:
        return 1

    out_obj = {
        "description": "GTA V Enhanced zh-HK 0.20 Track Changes import from 75 SDLXLIFFs (editor y.sunnylai + Antigravity)",
        "version": "0.20",
        "count": len(entries),
        "stats": dict(stats),
        "entries": entries,
    }
    OUT_PATH.write_text(json.dumps(out_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
