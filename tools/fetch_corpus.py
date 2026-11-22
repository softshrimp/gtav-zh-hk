#!/usr/bin/env python3
"""Fetch upstream GTA V text corpora and OpenIV Package Format notes."""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_DIR = ROOT / "data" / "upstream"
LEDGER_DIR = ROOT / "data" / "ledger"


def run(cmd: list[str], cwd: Path | None = None) -> str:
    res = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"Command {cmd} failed with {res.returncode}:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    return res.stdout.strip()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def sparse_clone(url: str, dest: Path, sparse_paths: Iterable[str]) -> str:
    if (dest / ".git").is_dir():
        run(["git", "sparse-checkout", "set", "--no-cone", *sparse_paths], cwd=dest)
        return run(["git", "rev-parse", "HEAD"], cwd=dest)

    dest.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            "git",
            "clone",
            "--depth",
            "1",
            "--filter=blob:none",
            "--sparse",
            url,
            str(dest),
        ]
    )
    run(["git", "sparse-checkout", "set", "--no-cone", *sparse_paths], cwd=dest)
    return run(["git", "rev-parse", "HEAD"], cwd=dest)


def fetch_oiv_notes(oiv_dir: Path, oiv_commit: str) -> None:
    LEDGER_DIR.mkdir(parents=True, exist_ok=True)
    readme_files = sorted(oiv_dir.rglob("*.md")) + sorted(oiv_dir.rglob("*.xsd")) + sorted(oiv_dir.rglob("*.xml"))
    lines = [
        "# OpenIV Package Format 2.2 Specification Notes",
        "",
        f"- Source repo: `https://github.com/OpenIV-Team/OpenIV-PackageFormat`",
        f"- Commit SHA: `{oiv_commit}`",
        f"- Retrieved at: `{datetime.now(timezone.utc).isoformat()}`",
        "",
        "## Files inspected",
        "",
    ]
    for f in readme_files[:40]:
        lines.append(f"- `{f.relative_to(oiv_dir)}` ({f.stat().st_size} bytes)")

    lines.extend(["", "## Key specifications", ""])
    for f in readme_files:
        if f.suffix.lower() in {".md", ".xsd", ".xml"}:
            text = f.read_text(encoding="utf-8", errors="replace")
            rel = f.relative_to(oiv_dir)
            if str(rel) == "specification/versions/2.2.md" or any(
                k in text.lower() for k in ("rpf", "archive", "assembly", "version", "five")
            ):
                lines.append(f"### `{rel}`")
                lines.append("```")
                limit = None if str(rel) == "specification/versions/2.2.md" else 150
                lines.extend(text.splitlines()[:limit])
                lines.append("```")
                lines.append("")

    (LEDGER_DIR / "oiv_spec_notes.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    UPSTREAM_DIR.mkdir(parents=True, exist_ok=True)
    LEDGER_DIR.mkdir(parents=True, exist_ok=True)

    lollolong_dir = UPSTREAM_DIR / "lollolong-gxt2"
    lollolong_sha = sparse_clone(
        "https://github.com/lollolong/gxt2.git",
        lollolong_dir,
        [
            "/text/chinese_rel/",
            "/text/chinesesimp_rel/",
            "/text/american_rel/",
            "/labels.txt",
            "/LICENSE",
        ],
    )

    cndub_dir = UPSTREAM_DIR / "gtav-cndub"
    cndub_sha = sparse_clone(
        "https://github.com/Katock-Cricket/GTAV-CNDub-Agent.git",
        cndub_dir,
        [
            "/subtitles/cn/",
            "/subtitles/cnsim/",
            "/subtitles/en/",
            "/LICENSE",
        ],
    )

    oiv_dir = UPSTREAM_DIR / "openiv-packageformat"
    oiv_sha = sparse_clone(
        "https://github.com/OpenIV-Team/OpenIV-PackageFormat.git",
        oiv_dir,
        ["/*"],
    )
    fetch_oiv_notes(oiv_dir, oiv_sha)

    key_files = {}
    for rel in [
        "lollolong-gxt2/text/chinese_rel/global.gxt2",
        "lollolong-gxt2/text/chinesesimp_rel/global.gxt2",
        "lollolong-gxt2/text/american_rel/global.gxt2",
        "lollolong-gxt2/labels.txt",
        "lollolong-gxt2/LICENSE",
        "gtav-cndub/subtitles/cn/global.oxt",
        "gtav-cndub/subtitles/cnsim/global.oxt",
        "gtav-cndub/subtitles/en/global.oxt",
        "gtav-cndub/LICENSE",
    ]:
        p = UPSTREAM_DIR / rel
        if not p.is_file():
            raise FileNotFoundError(f"Expected upstream file missing: {p}")
        key_files[rel] = {
            "size": p.stat().st_size,
            "sha256": sha256_file(p),
        }

    cn_oxts = sorted((cndub_dir / "subtitles" / "cn").glob("*.oxt"))
    cnsim_oxts = sorted((cndub_dir / "subtitles" / "cnsim").glob("*.oxt"))
    en_oxts = sorted((cndub_dir / "subtitles" / "en").glob("*.oxt"))

    sources = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "repositories": {
            "lollolong-gxt2": {
                "url": "https://github.com/lollolong/gxt2",
                "commit": lollolong_sha,
                "license": "MIT",
            },
            "gtav-cndub": {
                "url": "https://github.com/Katock-Cricket/GTAV-CNDub-Agent",
                "commit": cndub_sha,
                "license": "MIT",
                "oxt_counts": {
                    "cn": len(cn_oxts),
                    "cnsim": len(cnsim_oxts),
                    "en": len(en_oxts),
                },
            },
            "openiv-packageformat": {
                "url": "https://github.com/OpenIV-Team/OpenIV-PackageFormat",
                "commit": oiv_sha,
            },
        },
        "key_files": key_files,
    }

    sources_path = UPSTREAM_DIR / "SOURCES.json"
    sources_path.write_text(
        json.dumps(sources, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Fetched corpora successfully. Wrote {sources_path}")
    print(f"lollolong-gxt2 @ {lollolong_sha[:12]}")
    print(f"gtav-cndub @ {cndub_sha[:12]} (cn={len(cn_oxts)}, cnsim={len(cnsim_oxts)}, en={len(en_oxts)})")
    print(f"openiv-packageformat @ {oiv_sha[:12]}")


if __name__ == "__main__":
    main()
