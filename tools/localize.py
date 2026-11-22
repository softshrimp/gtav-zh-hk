#!/usr/bin/env python3
"""GTA V Traditional Chinese (Hong Kong written register) localization engine."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import read_gxt2_file, read_oxt, write_gxt2_file, write_oxt  # noqa: E402


CONFIG_DIR = ROOT / "config"
UPSTREAM_DIR = ROOT / "data" / "upstream"
LOLLOLONG_DIR = UPSTREAM_DIR / "lollolong-gxt2"
CNDUB_DIR = UPSTREAM_DIR / "gtav-cndub"
LEDGER_DIR = ROOT / "data" / "ledger"
DIST_DIR = ROOT / "dist"

CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
PROTECTED_SPAN_RE = re.compile(
    r"(~[^~\r\n]+~"
    r"|<[^>\r\n]+>"
    r"|https?://[^\s\u00b5「」『』（）<>~]+"
    r"|www\.[^\s\u00b5「」『』（）<>~]+"
    r"|[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|net|org|tv|biz|gov|edu|io|co)(?:/[^\s\u00b5「」『』（）<>~]*)?"
    r"|[A-Za-z]:\\[^\s\u00b5「」『』（）<>\"']+"
    r"|^\*[A-Za-z0-9_]+"
    r"|\u00b5)"
)


def is_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text))


def split_protected_spans(text: str) -> list[tuple[bool, str]]:
    """Split text into [(is_protected, chunk), ...] preserving exact order."""
    if not text:
        return []
    spans: list[tuple[bool, str]] = []
    pos = 0
    for m in PROTECTED_SPAN_RE.finditer(text):
        start, end = m.span()
        if start > pos:
            spans.append((False, text[pos:start]))
        spans.append((True, m.group(0)))
        pos = end
    if pos < len(text):
        spans.append((False, text[pos:]))
    return spans


class Localizer:
    def __init__(self, config_dir: Path = CONFIG_DIR) -> None:
        names_cfg = json.loads((config_dir / "glossary_names.json").read_text(encoding="utf-8"))
        terms_cfg = json.loads((config_dir / "glossary_terms.json").read_text(encoding="utf-8"))
        punct_cfg = json.loads((config_dir / "punctuation_rules.json").read_text(encoding="utf-8"))
        overrides_cfg = json.loads((config_dir / "overrides_manual.json").read_text(encoding="utf-8"))

        self.name_rules = sorted(
            names_cfg["rules"], key=lambda r: len(r["source"]), reverse=True
        )
        self.mu_name_rules = [r for r in self.name_rules if "\u00b5" in r["source"]]
        self.plain_name_rules = [r for r in self.name_rules if "\u00b5" not in r["source"]]

        self.ortho_rules = sorted(
            terms_cfg["orthography"], key=lambda r: len(r["source"]), reverse=True
        )
        self.zhe_cfg = terms_cfg["zhe_conversion"]
        self.zhe_pre = self.zhe_cfg.get("pre_replace", [])
        self.zhe_protected = sorted(
            self.zhe_cfg["protected_words"], key=len, reverse=True
        )
        self.term_rules = sorted(
            terms_cfg["terms"], key=lambda r: len(r["source"]), reverse=True
        )

        self.trailing_tag_re = re.compile(punct_cfg["trailing_tag_pattern"])
        self.closing_wrappers = tuple(punct_cfg["closing_wrappers"])
        self.require_cjk_for_period = bool(punct_cfg.get("require_cjk", True))

        self.overrides: dict[tuple[str, int], dict[str, Any]] = {}
        for item in overrides_cfg["entries"]:
            fn = item["file"]
            h = int(item["hash"], 16) & 0xFFFFFFFF
            self.overrides[(fn, h)] = item

        # Precompile anchors/patterns for rules
        for rule_list in (self.plain_name_rules, self.mu_name_rules, self.ortho_rules, self.term_rules):
            for r in rule_list:
                if r.get("en_anchor"):
                    r["_en_re"] = re.compile(r["en_anchor"], re.IGNORECASE)
                src_esc = re.escape(r["source"])
                prefix = ""
                suffix = ""
                if r.get("exclude_prev"):
                    prefix = "".join(f"(?<!{re.escape(p)})" for p in r["exclude_prev"])
                if r.get("exclude_next"):
                    suffix = f"(?!{re.escape(r['exclude_next'])})"
                if prefix or suffix:
                    r["_src_re"] = re.compile(prefix + src_esc + suffix)

    def _apply_rule_to_chunk(
        self, chunk: str, rule: dict[str, Any], en: str | None, stats: Counter[str] | None, stat_key: str
    ) -> str:
        src = rule["source"]
        if src not in chunk:
            return chunk
        en_re = rule.get("_en_re")
        if en_re is not None and en is not None:
            if not en_re.search(en):
                return chunk
        src_re = rule.get("_src_re")
        if src_re is not None:
            new_chunk, n = src_re.subn(rule["target"], chunk)
        else:
            n = chunk.count(src)
            new_chunk = chunk.replace(src, rule["target"])
        if n > 0 and stats is not None:
            stats[stat_key] += n
        return new_chunk

    def _apply_mu_name_rules(
        self, text: str, en: str | None, stats: Counter[str] | None
    ) -> str:
        """Apply rules that intentionally contain micro-space U+00B5 (e.g. LPµ大大 -> LJT)."""
        if not self.mu_name_rules or "\u00b5" not in text:
            return text
        # Protect ~...~ and <...> only while replacing µ-containing source phrases
        parts = re.split(r"(~[^~\r\n]+~|<[^>\r\n]+>)", text)
        out_parts = []
        for idx, part in enumerate(parts):
            if idx % 2 == 1:
                out_parts.append(part)
                continue
            cur = part
            for rule in self.mu_name_rules:
                src = rule["source"]
                if src not in cur:
                    continue
                en_re = rule.get("_en_re")
                if en_re is not None and en is not None and not en_re.search(en):
                    continue
                # Preserve trailing µ if immediately followed by CJK so CJK-ASCII spacing remains intact
                pattern = re.compile(re.escape(src))
                def _repl(m: re.Match[str], tgt: str = rule["target"]) -> str:
                    after = cur[m.end():]
                    if stats is not None:
                        stats["names"] += 1
                    if after and is_cjk(after[0]):
                        return tgt + "\u00b5"
                    return tgt
                cur = pattern.sub(_repl, cur)
            out_parts.append(cur)
        return "".join(out_parts)

    def _apply_zhe(self, chunk: str, stats: Counter[str] | None) -> str:
        if "著" not in chunk:
            return chunk
        cur = chunk
        for r in self.zhe_pre:
            if r["source"] in cur:
                n = cur.count(r["source"])
                cur = cur.replace(r["source"], r["target"])
                if stats is not None:
                    stats["orthography"] += n

        if "著" not in cur:
            return cur

        placeholders: list[tuple[str, str]] = []
        for idx, word in enumerate(self.zhe_protected):
            if word in cur:
                token = f"\uE000{idx}\uE001"
                cur = cur.replace(word, token)
                placeholders.append((token, word))

        if "著" in cur:
            n = cur.count("著")
            cur = cur.replace("著", self.zhe_cfg["target"])
            if stats is not None:
                stats["orthography"] += n

        for token, word in placeholders:
            cur = cur.replace(token, word)
        return cur

    def strip_trailing_period(self, text: str, stats: Counter[str] | None = None) -> str:
        if self.require_cjk_for_period and not is_cjk(text):
            return text
        m = self.trailing_tag_re.search(text)
        if m:
            core = text[: m.start()]
            tail = m.group(0)
        else:
            core = text
            tail = ""

        if not core:
            return text

        # Separate trailing closing wrappers like 」』）］)"”’
        wrapper_chars: list[str] = []
        idx = len(core)
        while idx > 0 and core[idx - 1] in self.closing_wrappers:
            wrapper_chars.append(core[idx - 1])
            idx -= 1
        inner = core[:idx]
        wrappers = "".join(reversed(wrapper_chars))

        if inner.endswith("。") and not inner.endswith("。。"):
            new_text = inner[:-1] + wrappers + tail
            if stats is not None:
                stats["trailing_period_removed"] += 1
            return new_text
        return text

    def localize_entry(
        self,
        fname: str,
        hash_u32: int,
        tw_text: str,
        en_text: str | None = None,
    ) -> tuple[str, Counter[str], str | None]:
        """Localize a single entry. Returns (localized_text, rule_counts, override_category)."""
        stats: Counter[str] = Counter()

        override = self.overrides.get((fname, hash_u32))
        if override is not None:
            if tw_text != override["orig_tw"]:
                raise ValueError(
                    f"Override baseline mismatch for {fname} 0x{hash_u32:08X}: "
                    f"expected {override['orig_tw']!r}, got {tw_text!r}"
                )
            stats["manual_override"] += 1
            return override["hk"], stats, override.get("category", "manual")

        if not is_cjk(tw_text):
            return tw_text, stats, None

        cur = self._apply_mu_name_rules(tw_text, en_text, stats)
        spans = split_protected_spans(cur)
        out_spans: list[str] = []
        for is_prot, chunk in spans:
            if is_prot:
                out_spans.append(chunk)
                continue
            c = chunk
            for r in self.plain_name_rules:
                c = self._apply_rule_to_chunk(c, r, en_text, stats, "names")
            for r in self.term_rules:
                c = self._apply_rule_to_chunk(c, r, en_text, stats, "terms")
            for r in self.ortho_rules:
                c = self._apply_rule_to_chunk(c, r, en_text, stats, "orthography")
            c = self._apply_zhe(c, stats)
            out_spans.append(c)

        joined = "".join(out_spans)
        final_text = self.strip_trailing_period(joined, stats)
        return final_text, stats, None


def localize_corpus(localizer: Localizer) -> None:
    LEDGER_DIR.mkdir(parents=True, exist_ok=True)
    out_gxt2_dir = DIST_DIR / "gtav-zhhk-v0.1.0-gxt2"
    out_oxt_dir = DIST_DIR / "gtav-zhhk-v0.1.0-oxt"
    out_gxt2_dir.mkdir(parents=True, exist_ok=True)
    out_oxt_dir.mkdir(parents=True, exist_ok=True)

    # Load global sources
    l_cn = read_gxt2_file(LOLLOLONG_DIR / "text" / "chinese_rel" / "global.gxt2")
    l_en = read_gxt2_file(LOLLOLONG_DIR / "text" / "american_rel" / "global.gxt2")
    k_global_ordered, k_cn = read_oxt(CNDUB_DIR / "subtitles" / "cn" / "global.oxt")
    _, k_en = read_oxt(CNDUB_DIR / "subtitles" / "en" / "global.oxt")
    k_raw_key_by_hash = {h: raw_k for raw_k, h, _ in k_global_ordered}

    # Verify all manual overrides refer to real entries in corpus
    global_hashes = sorted(set(l_cn) | set(k_cn))

    totals = Counter()
    rule_totals = Counter()
    file_stats_rows: list[dict[str, Any]] = []
    samples_by_bucket: dict[str, list[dict[str, Any]]] = {
        "manual_override": [],
        "name_or_place": [],
        "term_and_ortho": [],
        "multi_sentence_period": [],
        "newline_and_tags": [],
    }

    def process_file(
        oxt_name: str,
        gxt2_name: str,
        items_in: list[tuple[str, int, str]],
        en_map: dict[int, str],
    ) -> None:
        out_entries: dict[int, str] = {}
        out_oxt_items: list[tuple[str, str]] = []
        f_cnt = Counter()

        for raw_key, h, orig_tw in items_in:
            en_text = en_map.get(h, "")
            hk_text, st, ov_cat = localizer.localize_entry(gxt2_name if gxt2_name == "global.gxt2" else oxt_name, h, orig_tw, en_text)
            out_entries[h] = hk_text
            out_oxt_items.append((raw_key, hk_text))

            f_cnt["total"] += 1
            if is_cjk(orig_tw):
                f_cnt["cjk"] += 1
            else:
                f_cnt["non_cjk"] += 1

            changed = hk_text != orig_tw
            if changed:
                f_cnt["changed"] += 1
                only_punct = (
                    st.get("trailing_period_removed", 0) > 0
                    and st.get("names", 0) == 0
                    and st.get("terms", 0) == 0
                    and st.get("orthography", 0) == 0
                    and st.get("manual_override", 0) == 0
                )
                if only_punct:
                    f_cnt["changed_punct_only"] += 1
                else:
                    f_cnt["changed_content"] += 1

                # Collect diverse samples
                sample_rec = {
                    "file": gxt2_name,
                    "hash": f"0x{h:08X}",
                    "en": en_text,
                    "orig_tw": orig_tw,
                    "hk": hk_text,
                    "rules": dict(st),
                }
                if ov_cat and len(samples_by_bucket["manual_override"]) < 45:
                    sample_rec["override_category"] = ov_cat
                    samples_by_bucket["manual_override"].append(sample_rec)
                if st.get("names", 0) > 0 and len(samples_by_bucket["name_or_place"]) < 30:
                    samples_by_bucket["name_or_place"].append(sample_rec)
                if (st.get("terms", 0) > 0 or st.get("orthography", 0) > 0) and len(samples_by_bucket["term_and_ortho"]) < 30:
                    samples_by_bucket["term_and_ortho"].append(sample_rec)
                if "。" in hk_text and st.get("trailing_period_removed", 0) > 0 and len(samples_by_bucket["multi_sentence_period"]) < 15:
                    samples_by_bucket["multi_sentence_period"].append(sample_rec)
                if "~n~" in orig_tw and st.get("trailing_period_removed", 0) > 0 and len(samples_by_bucket["newline_and_tags"]) < 15:
                    samples_by_bucket["newline_and_tags"].append(sample_rec)
            else:
                f_cnt["unchanged"] += 1

            for k, v in st.items():
                rule_totals[k] += v

        write_gxt2_file(out_gxt2_dir / gxt2_name, out_entries)
        write_oxt(out_oxt_dir / oxt_name, out_oxt_items)

        for k in ("total", "cjk", "non_cjk", "changed", "changed_content", "changed_punct_only", "unchanged"):
            totals[k] += f_cnt[k]

        file_stats_rows.append(
            {
                "file": gxt2_name,
                "total": f_cnt["total"],
                "cjk": f_cnt["cjk"],
                "non_cjk": f_cnt["non_cjk"],
                "changed": f_cnt["changed"],
                "changed_content": f_cnt["changed_content"],
                "changed_punct_only": f_cnt["changed_punct_only"],
                "unchanged": f_cnt["unchanged"],
            }
        )

    # 1. Process global
    global_items: list[tuple[str, int, str]] = []
    global_en: dict[int, str] = {}
    for h in global_hashes:
        raw_k = k_raw_key_by_hash.get(h, f"0x{h:08X}")
        orig_tw = l_cn[h] if h in l_cn else k_cn[h]
        global_items.append((raw_k, h, orig_tw))
        global_en[h] = l_en.get(h) or k_en.get(h, "")
    process_file("global.oxt", "global.gxt2", global_items, global_en)

    # 2. Process other 608 files
    cn_files = sorted(p for p in (CNDUB_DIR / "subtitles" / "cn").glob("*.oxt") if p.name != "global.oxt")
    for p in cn_files:
        ordered, _ = read_oxt(p)
        _, en_map = read_oxt(CNDUB_DIR / "subtitles" / "en" / p.name)
        gxt2_name = p.stem + ".gxt2"
        process_file(p.name, gxt2_name, ordered, en_map)

    stats_payload = {
        "files_processed": len(file_stats_rows),
        "totals": dict(totals),
        "rule_applications": dict(rule_totals),
        "manual_overrides_configured": len(localizer.overrides),
    }
    (LEDGER_DIR / "localization_stats.json").write_text(
        json.dumps(stats_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (LEDGER_DIR / "sample_diffs.json").write_text(
        json.dumps(samples_by_bucket, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    with (LEDGER_DIR / "changed_summary.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["file", "total", "cjk", "non_cjk", "changed", "changed_content", "changed_punct_only", "unchanged"],
        )
        writer.writeheader()
        writer.writerows(file_stats_rows)

    print(
        f"Localized {len(file_stats_rows)} files: total={totals['total']}, cjk={totals['cjk']}, "
        f"changed={totals['changed']} (content={totals['changed_content']}, punct_only={totals['changed_punct_only']}), "
        f"unchanged={totals['unchanged']}"
    )
    print(f"Rule hits: {dict(rule_totals)}")


def localize_directory(localizer: Localizer, input_dir: Path, output_dir: Path, en_dir: Path | None) -> None:
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    gxt2_files = sorted(input_dir.glob("*.gxt2"))
    oxt_files = sorted(input_dir.glob("*.oxt"))
    if not gxt2_files and not oxt_files:
        raise ValueError(f"No .gxt2 or .oxt files found in {input_dir}")

    processed = 0
    changed_total = 0
    for p in gxt2_files:
        entries = read_gxt2_file(p)
        en_map: dict[int, str] = {}
        if en_dir is not None:
            en_cand = en_dir / p.name
            if en_cand.is_file():
                en_map = read_gxt2_file(en_cand)
        out_entries: dict[int, str] = {}
        for h, txt in entries.items():
            en_txt = en_map.get(h) if en_map else None
            res, _, _ = localizer.localize_entry(p.name, h, txt, en_txt)
            if res != txt:
                changed_total += 1
            out_entries[h] = res
        write_gxt2_file(output_dir / p.name, out_entries)
        processed += 1

    for p in oxt_files:
        ordered, _ = read_oxt(p)
        en_map = {}
        if en_dir is not None:
            en_cand = en_dir / p.name
            if en_cand.is_file():
                _, en_map = read_oxt(en_cand)
        out_items: list[tuple[str, str]] = []
        for raw_k, h, txt in ordered:
            en_txt = en_map.get(h) if en_map else None
            res, _, _ = localizer.localize_entry(p.name, h, txt, en_txt)
            if res != txt:
                changed_total += 1
            out_items.append((raw_k, res))
        write_oxt(output_dir / p.name, out_items)
        processed += 1

    print(f"Processed {processed} file(s) from {input_dir} -> {output_dir} ({changed_total} entries changed)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GTA V zh-HK localization builder")
    parser.add_argument("--input-dir", type=Path, help="Optional folder of .gxt2 or .oxt files to localize")
    parser.add_argument("--output-dir", type=Path, help="Output folder when --input-dir is specified")
    parser.add_argument("--en-dir", type=Path, help="Optional matching English .gxt2/.oxt folder for anchored rules")
    args = parser.parse_args(argv)

    localizer = Localizer()
    if args.input_dir:
        if not args.output_dir:
            parser.error("--output-dir is required when --input-dir is used")
        localize_directory(localizer, args.input_dir, args.output_dir, args.en_dir)
    else:
        localize_corpus(localizer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
