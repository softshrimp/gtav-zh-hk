"""Trados Studio 2026 SDLXLIFF Track Changes engine & zero-untracked-edit verifier.

Applies text revisions strictly as Trados Studio 2026 Track Changes
(<mrk mtype="x-sdl-deleted"> and <mrk mtype="x-sdl-added"> backed by
<rev-def> in <doc-info><rev-defs>), preserving all existing editor Track Changes,
inline <x/> tags, namespaces, and UTF-8 BOM.
"""

from __future__ import annotations

import copy
import datetime
import difflib
import json
import re
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import lxml.etree as LET

NS_XLIFF = "urn:oasis:names:tc:xliff:document:1.2"
NS_SDL = "http://sdl.com/FileTypes/SdlXliff/1.0"
XML_BOM = b"\xef\xbb\xbf"
XML_DECL = b'<?xml version="1.0" encoding="utf-8"?>'
TOKEN_RE = re.compile(r"⟦(\d+)⟧")


def load_font_codepoints(glyphs_path: Path) -> set[int]:
    data = json.loads(glyphs_path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "codepoints" in data:
        return set(int(c) for c in data["codepoints"])
    raise ValueError(f"Unexpected font glyph JSON structure in {glyphs_path}")


def is_font_safe(text: str, cp_set: set[int]) -> Tuple[bool, List[str]]:
    bad = []
    for ch in text:
        o = ord(ch)
        if o > 127 and o not in cp_set:
            bad.append(f"{ch}(U+{o:04X})")
    return (len(bad) == 0, bad)


def has_track_changes(seg_mrk: LET._Element) -> bool:
    for el in seg_mrk.iter(f"{{{NS_XLIFF}}}mrk"):
        if el is seg_mrk:
            continue
        if el.attrib.get("mtype") in ("x-sdl-deleted", "x-sdl-added"):
            return True
    return False


def tokenize_seg_mrk(seg_mrk: LET._Element) -> Tuple[str, List[LET._Element]]:
    """Return (tokenized_text, inline_elements) for a <mrk mtype='seg'> without Track Changes.

    Every inline child element (e.g. <x id='...'/>) is replaced by ⟦i⟧.
    """
    parts: List[str] = []
    inline_elems: List[LET._Element] = []
    if seg_mrk.text:
        parts.append(seg_mrk.text)
    for idx, ch in enumerate(seg_mrk):
        inline_elems.append(ch)
        parts.append(f"⟦{idx}⟧")
        if ch.tail:
            parts.append(ch.tail)
    return "".join(parts), inline_elems


def extract_source_text_tokenized(seg_mrk: LET._Element) -> str:
    parts: List[str] = []
    if seg_mrk.text:
        parts.append(seg_mrk.text)
    for idx, ch in enumerate(seg_mrk):
        parts.append(f"⟦{idx}⟧")
        if ch.tail:
            parts.append(ch.tail)
    return "".join(parts)


def split_tokenized_runs(tokenized: str, expected_count: int) -> List[str]:
    """Split a tokenized string into exactly (expected_count + 1) text runs around ⟦0⟧..⟦k-1⟧."""
    tokens = [int(m.group(1)) for m in TOKEN_RE.finditer(tokenized)]
    if tokens != list(range(expected_count)):
        raise ValueError(f"Token mismatch: expected {list(range(expected_count))}, got {tokens}")
    runs: List[str] = []
    pos = 0
    for m in TOKEN_RE.finditer(tokenized):
        runs.append(tokenized[pos:m.start()])
        pos = m.end()
    runs.append(tokenized[pos:])
    return runs


def ensure_rev_defs(root: LET._Element) -> LET._Element:
    doc_info = root.find(f"{{{NS_SDL}}}doc-info")
    if doc_info is None:
        raise ValueError("Missing <sdl:doc-info> in SDLXLIFF")
    rev_defs = doc_info.find(f"{{{NS_SDL}}}rev-defs")
    if rev_defs is not None:
        return rev_defs
    # Create <rev-defs> in default SDL namespace of <doc-info>
    rev_defs = LET.Element(f"{{{NS_SDL}}}rev-defs")
    rep_defs = doc_info.find(f"{{{NS_SDL}}}rep-defs")
    if rep_defs is not None:
        idx = list(doc_info).index(rep_defs) + 1
        doc_info.insert(idx, rev_defs)
    else:
        doc_info.insert(0, rev_defs)
    return rev_defs


def apply_track_changes_to_seg(
    seg_mrk: LET._Element,
    new_tokenized: str,
    rev_defs: LET._Element,
    author: str = "Antigravity",
    timestamp: Optional[str] = None,
) -> bool:
    """Apply new_tokenized to seg_mrk using Trados Track Changes. Returns True if modified."""
    if has_track_changes(seg_mrk):
        return False

    old_tokenized, inline_elems = tokenize_seg_mrk(seg_mrk)
    if new_tokenized == old_tokenized:
        return False

    old_runs = split_tokenized_runs(old_tokenized, len(inline_elems))
    new_runs = split_tokenized_runs(new_tokenized, len(inline_elems))

    if timestamp is None:
        timestamp = datetime.datetime.now().strftime("%m/%d/%Y %H:%M:%S")

    # Build new children & text for seg_mrk
    new_children: List[LET._Element] = []
    head_text_parts: List[str] = []

    def append_text(txt: str) -> None:
        if not txt:
            return
        if not new_children:
            head_text_parts.append(txt)
        else:
            prev = new_children[-1]
            prev.tail = (prev.tail or "") + txt

    for run_idx, (old_r, new_r) in enumerate(zip(old_runs, new_runs)):
        if old_r == new_r:
            append_text(old_r)
        else:
            sm = difflib.SequenceMatcher(None, old_r, new_r, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal":
                    append_text(old_r[i1:i2])
                elif op in ("delete", "replace"):
                    del_id = str(uuid.uuid4())
                    rd = LET.SubElement(
                        rev_defs,
                        f"{{{NS_SDL}}}rev-def",
                        id=del_id,
                        type="Delete",
                        author=author,
                        date=timestamp,
                    )
                    del_mrk = LET.Element(
                        f"{{{NS_XLIFF}}}mrk",
                        mtype="x-sdl-deleted",
                    )
                    del_mrk.attrib[f"{{{NS_SDL}}}revid"] = del_id
                    del_mrk.text = old_r[i1:i2]
                    new_children.append(del_mrk)
                    if op == "replace":
                        add_id = str(uuid.uuid4())
                        LET.SubElement(
                            rev_defs,
                            f"{{{NS_SDL}}}rev-def",
                            id=add_id,
                            author=author,
                            date=timestamp,
                        )
                        add_mrk = LET.Element(
                            f"{{{NS_XLIFF}}}mrk",
                            mtype="x-sdl-added",
                        )
                        add_mrk.attrib[f"{{{NS_SDL}}}revid"] = add_id
                        add_mrk.text = new_r[j1:j2]
                        new_children.append(add_mrk)
                elif op == "insert":
                    add_id = str(uuid.uuid4())
                    LET.SubElement(
                        rev_defs,
                        f"{{{NS_SDL}}}rev-def",
                        id=add_id,
                        author=author,
                        date=timestamp,
                    )
                    add_mrk = LET.Element(
                        f"{{{NS_XLIFF}}}mrk",
                        mtype="x-sdl-added",
                    )
                    add_mrk.attrib[f"{{{NS_SDL}}}revid"] = add_id
                    add_mrk.text = new_r[j1:j2]
                    new_children.append(add_mrk)

        if run_idx < len(inline_elems):
            elem_copy = copy.deepcopy(inline_elems[run_idx])
            elem_copy.tail = None
            new_children.append(elem_copy)

    # Mutate seg_mrk cleanly
    for ch in list(seg_mrk):
        seg_mrk.remove(ch)
    seg_mrk.text = "".join(head_text_parts) if head_text_parts else None
    for ch in new_children:
        seg_mrk.append(ch)

    return True


def serialize_sdlxliff(root: LET._Element) -> bytes:
    body = LET.tostring(root, encoding="utf-8", xml_declaration=False)
    return XML_BOM + XML_DECL + body


def apply_edits_to_file(
    src_path: Path,
    dst_path: Path,
    edits_by_mid: Dict[str, str],
    author: str = "Antigravity",
    timestamp: Optional[str] = None,
) -> int:
    parser = LET.XMLParser(remove_blank_text=False)
    tree = LET.parse(str(src_path), parser)
    root = tree.getroot()
    rev_defs = ensure_rev_defs(root)
    applied = 0
    for tu in root.iter(f"{{{NS_XLIFF}}}trans-unit"):
        tgt = tu.find(f"{{{NS_XLIFF}}}target")
        if tgt is None:
            continue
        for seg_mrk in tgt.iter(f"{{{NS_XLIFF}}}mrk"):
            if seg_mrk.attrib.get("mtype") != "seg":
                continue
            mid = seg_mrk.attrib.get("mid", "")
            if mid in edits_by_mid:
                if apply_track_changes_to_seg(seg_mrk, edits_by_mid[mid], rev_defs, author=author, timestamp=timestamp):
                    applied += 1

    out_bytes = serialize_sdlxliff(root)
    tmp_path = dst_path.with_suffix(dst_path.suffix + ".tmp")
    tmp_path.write_bytes(out_bytes)
    tmp_path.replace(dst_path)
    return applied


def _reconstruct_seg(seg_mrk: LET._Element, mode: str) -> Tuple[str, List[Tuple[str, str]]]:
    """Reconstruct 'old' (before Track Changes) or 'new' (after Track Changes) text + inline tag signature."""
    parts: List[str] = []
    tags: List[Tuple[str, str]] = []
    inline_counter = 0

    def walk(node: LET._Element, cur_mode: str) -> None:
        nonlocal inline_counter
        ln = LET.QName(node).localname
        if ln == "mrk" and node is not seg_mrk:
            mt = node.attrib.get("mtype", "")
            if mt == "x-sdl-deleted":
                next_mode = "old"
            elif mt == "x-sdl-added":
                next_mode = "new"
            else:
                next_mode = cur_mode
        elif ln != "mrk":
            tags.append((ln, node.attrib.get("id", "")))
            tok = f"⟦{inline_counter}⟧"
            inline_counter += 1
            if (mode == "old" and cur_mode in ("both", "old")) or (mode == "new" and cur_mode in ("both", "new")):
                parts.append(tok)
            return
        else:
            next_mode = cur_mode

        if node.text:
            if (mode == "old" and next_mode in ("both", "old")) or (mode == "new" and next_mode in ("both", "new")):
                parts.append(node.text)
        for ch in node:
            walk(ch, next_mode)
            if ch.tail:
                if (mode == "old" and next_mode in ("both", "old")) or (mode == "new" and next_mode in ("both", "new")):
                    parts.append(ch.tail)

    walk(seg_mrk, "both")
    return "".join(parts), tags


def verify_file(backup_path: Path, modified_path: Path, cp_set: Optional[set[int]] = None) -> dict:
    """Exhaustive Zero-Untracked-Edit & Integrity Audit for one SDLXLIFF pair."""
    b_root = LET.parse(str(backup_path)).getroot()
    m_root = LET.parse(str(modified_path)).getroot()

    # Build rev_def map in modified
    rev_defs_map: Dict[str, dict] = {}
    doc_info = m_root.find(f"{{{NS_SDL}}}doc-info")
    if doc_info is not None:
        rd_parent = doc_info.find(f"{{{NS_SDL}}}rev-defs")
        if rd_parent is not None:
            for rd in rd_parent.findall(f"{{{NS_SDL}}}rev-def"):
                rev_defs_map[rd.attrib.get("id", "")] = dict(rd.attrib)

    def collect_segs(root: LET._Element) -> List[LET._Element]:
        out = []
        for tu in root.iter(f"{{{NS_XLIFF}}}trans-unit"):
            tgt = tu.find(f"{{{NS_XLIFF}}}target")
            if tgt is None:
                continue
            for m in tgt.iter(f"{{{NS_XLIFF}}}mrk"):
                if m.attrib.get("mtype") == "seg":
                    out.append(m)
        return out

    b_segs = collect_segs(b_root)
    m_segs = collect_segs(m_root)
    if len(b_segs) != len(m_segs):
        return {"ok": False, "error": f"Segment count mismatch: {len(b_segs)} vs {len(m_segs)}"}

    editor_tc_preserved = 0
    antigravity_tc_segs = 0
    untracked_errors = []
    revid_errors = []
    tag_errors = []
    font_errors = []

    for b_seg, m_seg in zip(b_segs, m_segs):
        mid = b_seg.attrib.get("mid", "")
        if b_seg.attrib.get("mid") != m_seg.attrib.get("mid"):
            untracked_errors.append(f"mid mismatch {mid} vs {m_seg.attrib.get('mid')}")
            continue

        if has_track_changes(b_seg):
            if LET.tostring(b_seg) != LET.tostring(m_seg):
                untracked_errors.append(f"Editor TC seg mid={mid} was altered!")
            else:
                editor_tc_preserved += 1
            continue

        b_text, b_tags = tokenize_seg_mrk(b_seg)
        b_tag_sig = [(LET.QName(e).localname, e.attrib.get("id", "")) for e in b_tags]
        m_old_text, m_tags = _reconstruct_seg(m_seg, "old")

        if b_text != m_old_text:
            untracked_errors.append(f"Untracked edit in mid={mid}: backup={b_text!r} vs reconstructed_old={m_old_text!r}")
        if b_tag_sig != m_tags:
            tag_errors.append(f"Tag mismatch in mid={mid}: {b_tag_sig} vs {m_tags}")

        if has_track_changes(m_seg):
            antigravity_tc_segs += 1
            for mrk in m_seg.iter(f"{{{NS_XLIFF}}}mrk"):
                if mrk is m_seg:
                    continue
                mt = mrk.attrib.get("mtype", "")
                rid = mrk.attrib.get(f"{{{NS_SDL}}}revid", "")
                if rid not in rev_defs_map:
                    revid_errors.append(f"mid={mid} missing rev-def {rid}")
                    continue
                rdef = rev_defs_map[rid]
                if mt == "x-sdl-deleted" and rdef.get("type") != "Delete":
                    revid_errors.append(f"mid={mid} delete rev-def {rid} missing type='Delete'")
                elif mt == "x-sdl-added":
                    if "type" in rdef:
                        revid_errors.append(f"mid={mid} insert rev-def {rid} has unexpected type={rdef['type']}")
                    if cp_set is not None and mrk.text:
                        ok_f, bad_chars = is_font_safe(mrk.text, cp_set)
                        if not ok_f:
                            font_errors.append(f"mid={mid} added missing glyphs: {bad_chars}")

    ok = not (untracked_errors or revid_errors or tag_errors or font_errors)
    return {
        "ok": ok,
        "segments": len(b_segs),
        "editor_tc_preserved": editor_tc_preserved,
        "antigravity_tc_segs": antigravity_tc_segs,
        "untracked_errors": untracked_errors[:10],
        "revid_errors": revid_errors[:10],
        "tag_errors": tag_errors[:10],
        "font_errors": font_errors[:10],
    }
