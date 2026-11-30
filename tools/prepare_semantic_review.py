#!/usr/bin/env python3
"""Extract unique (orig_tw, en) CJK pairs into resumable 180-item batches for semantic review."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from gxt2 import read_gxt2_file  # noqa: E402
from localize import is_cjk  # noqa: E402

CORE3_PREFIXES = ("update_update2__", "update_update__", "x64b__")
DEFAULT_BASE_DIR = ROOT / "work" / "enhanced_1158_16"
DEFAULT_BATCH_SIZE = 180


def make_semantic_key(orig_tw: str, en_clean: str) -> str:
    """Compute SHA-256 composite key for (orig_tw, en_text.strip())."""
    return hashlib.sha256((orig_tw + "\0" + en_clean).encode("utf-8")).hexdigest()


def _resolve_en_gxt2(en_root: Path, rel: Path) -> Path | None:
    mapped_parts = tuple(
        p.replace("chinesesimp", "american").replace("chinese", "american")
        for p in rel.parts[:-1]
    ) + (rel.parts[-1],)
    cand = en_root.joinpath(*mapped_parts)
    return cand if cand.is_file() else None


def _collect_group_files(cn_root: Path, containers: list[Path]) -> list[tuple[Path, Path]]:
    """Return (abs_cn_path, rel_path) sorted with global.gxt2 first, then story/other files."""
    files: list[tuple[Path, Path]] = []
    for c_dir in containers:
        for p in c_dir.rglob("*.gxt2"):
            files.append((p, p.relative_to(cn_root)))
    files.sort(key=lambda pair: (0 if pair[0].name.lower() == "global.gxt2" else 1, pair[1].as_posix().lower()))
    return files


def _write_batches(items: list[dict[str, Any]], out_dir: Path, batch_size: int) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("b_*.json"):
        old.unlink()

    batch_count = 0
    for start in range(0, len(items), batch_size):
        chunk = items[start : start + batch_size]
        payload = [
            {
                "id": idx,
                "key": item["key"],
                "file": item["file"],
                "hash": item["hash"],
                "en": item["en"],
                "orig_tw": item["orig_tw"],
                "cur_hk": item["cur_hk"],
            }
            for idx, item in enumerate(chunk)
        ]
        batch_path = out_dir / f"b_{batch_count:04d}.json"
        batch_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        batch_count += 1
    return batch_count


def prepare_batches(base_dir: Path, batch_size: int = DEFAULT_BATCH_SIZE) -> dict[str, Any]:
    cn_root = base_dir / "extracted" / "chinese"
    en_root = base_dir / "extracted" / "american"
    loc_root = base_dir / "localized"
    out_root = base_dir / "semantic_review"

    containers = sorted(p for p in cn_root.iterdir() if p.is_dir())
    core3_containers = [p for p in containers if p.name.startswith(CORE3_PREFIXES)]
    dlc_containers = [p for p in containers if not p.name.startswith(CORE3_PREFIXES)]

    core3_files = _collect_group_files(cn_root, core3_containers)
    dlc_files = _collect_group_files(cn_root, dlc_containers)

    core3_seen: set[str] = set()
    core3_items: list[dict[str, Any]] = []
    core3_raw_cjk = 0

    for cn_path, rel in core3_files:
        cn_entries = read_gxt2_file(cn_path)
        en_path = _resolve_en_gxt2(en_root, rel)
        en_entries = read_gxt2_file(en_path) if en_path is not None else {}
        loc_path = loc_root / rel
        loc_entries = read_gxt2_file(loc_path) if loc_path.is_file() else {}

        for h, orig_tw in cn_entries.items():
            if not is_cjk(orig_tw):
                continue
            core3_raw_cjk += 1
            en_clean = en_entries.get(h, "").strip()
            key = make_semantic_key(orig_tw, en_clean)
            if key in core3_seen:
                continue
            core3_seen.add(key)
            core3_items.append(
                {
                    "key": key,
                    "file": cn_path.name,
                    "hash": f"0x{h:08X}",
                    "en": en_clean,
                    "orig_tw": orig_tw,
                    "cur_hk": loc_entries.get(h, orig_tw),
                }
            )

    dlc_seen: set[str] = set()
    dlc_items: list[dict[str, Any]] = []
    dlc_raw_cjk = 0

    for cn_path, rel in dlc_files:
        cn_entries = read_gxt2_file(cn_path)
        en_path = _resolve_en_gxt2(en_root, rel)
        en_entries = read_gxt2_file(en_path) if en_path is not None else {}
        loc_path = loc_root / rel
        loc_entries = read_gxt2_file(loc_path) if loc_path.is_file() else {}

        for h, orig_tw in cn_entries.items():
            if not is_cjk(orig_tw):
                continue
            dlc_raw_cjk += 1
            en_clean = en_entries.get(h, "").strip()
            key = make_semantic_key(orig_tw, en_clean)
            if key in core3_seen or key in dlc_seen:
                continue
            dlc_seen.add(key)
            dlc_items.append(
                {
                    "key": key,
                    "file": cn_path.name,
                    "hash": f"0x{h:08X}",
                    "en": en_clean,
                    "orig_tw": orig_tw,
                    "cur_hk": loc_entries.get(h, orig_tw),
                }
            )

    core3_batches = _write_batches(core3_items, out_root / "core3_in", batch_size)
    dlc_batches = _write_batches(dlc_items, out_root / "dlc_in", batch_size)

    manifest = {
        "batch_size": batch_size,
        "core3": {
            "containers": [p.name for p in core3_containers],
            "files": len(core3_files),
            "raw_cjk_entries": core3_raw_cjk,
            "unique_pairs": len(core3_items),
            "batches": core3_batches,
            "dir": "core3_in",
        },
        "dlc": {
            "containers": [p.name for p in dlc_containers],
            "files": len(dlc_files),
            "raw_cjk_entries": dlc_raw_cjk,
            "unique_pairs": len(dlc_items),
            "batches": dlc_batches,
            "dir": "dlc_in",
        },
        "total_unique_pairs": len(core3_items) + len(dlc_items),
        "total_batches": core3_batches + dlc_batches,
    }
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare semantic review batches from extracted/localized GXT2 corpus")
    parser.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR)
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    args = parser.parse_args()

    manifest = prepare_batches(args.base_dir, args.batch_size)
    print(
        f"Core3: {manifest['core3']['unique_pairs']} unique pairs in {manifest['core3']['batches']} batches | "
        f"DLC: {manifest['dlc']['unique_pairs']} unique pairs in {manifest['dlc']['batches']} batches | "
        f"Total: {manifest['total_unique_pairs']} pairs, {manifest['total_batches']} batches"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
