#!/usr/bin/env python3
"""Prepare scope-audit batches for overrides_full_corpus.json (v0.2.2)."""
import hashlib, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from gxt2 import read_gxt2_file
from localize import _resolve_en_candidate, Localizer

base = ROOT / "work" / "enhanced_1158_16"
orig = base / "extracted" / "chinese"
en_dir = base / "extracted" / "american"
cfg_path = ROOT / "config" / "overrides_full_corpus.json"
backup = base / "overrides_full_corpus_v021_backup.json"
if not backup.exists():
    shutil.copy2(cfg_path, backup)

fc = json.loads(backup.read_text(encoding="utf-8"))["entries"]
loc = Localizer()
loc.full_corpus_overrides = {}

info = {}
for p in sorted(orig.rglob("*.gxt2")):
    rel = p.relative_to(orig)
    om = read_gxt2_file(p)
    ec = _resolve_en_candidate(en_dir, rel, p.name)
    em = read_gxt2_file(ec) if ec else {}
    for h, t in om.items():
        sha = hashlib.sha256(t.encode()).hexdigest()
        if sha not in fc:
            continue
        e = em.get(h, "").strip()
        if sha not in info:
            info[sha] = {"t": t, "ens": set(), "f": p.name, "h": h, "ens_first": e}
        if e:
            info[sha]["ens"].add(e)
            if not info[sha]["ens_first"]:
                info[sha]["ens_first"] = e

items = []
redundant = []
keep_prof = []
for sha, ov in fc.items():
    i = info[sha]
    bh, _, _ = loc.localize_entry(i["f"], i["h"], i["t"], i["ens_first"], strict_override=False)
    r = ov.get("reason", "")
    if ov["hk"] == bh:
        redundant.append(sha)
        continue
    if "v0.2.1 HK profanity rewrite" in r:
        keep_prof.append(sha)
        continue
    items.append({
        "sha": sha, "orig": i["t"], "base": bh, "ov": ov["hk"], "reason": r[:160],
        "multi_en": len(i["ens"]) > 1, "en": sorted(i["ens"])[:3],
    })

out = base / "scope_audit"
out.mkdir(exist_ok=True)
for f in out.glob("in_*.json"):
    f.unlink()
B = 150
for n in range(0, len(items), B):
    chunk = items[n:n + B]
    for k, it in enumerate(chunk):
        it["id"] = k
    (out / f"in_{n // B:04d}.json").write_text(json.dumps(chunk, ensure_ascii=False), encoding="utf-8")
(out / "meta.json").write_text(json.dumps({"redundant": redundant, "keep_prof": keep_prof, "n_items": len(items)}), encoding="utf-8")
print("redundant", len(redundant), "keep_prof", len(keep_prof), "to_audit", len(items), "batches", (len(items) + B - 1) // B)
