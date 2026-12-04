"""Are the files of my rebuild (eyes grown by me as whole runs, pictures and labels by copies of the builder's scripts
in fresh processes) the builder's files, byte for byte?

    /opt/vev/bin/python -I verify/code/v_bytes.py  ->  verify/work/v_bytes.json

Compared: every file under verify/work/rebuild/sets/<ROOT>/<set>/{images,labels/*}/ and under
verify/work/rebuild/work/r2/<ROOT>/r2_units_all_<slab>/{images,labels/*}/ with the file of the same relative path
under build/. Also: my whole-run digests (state and node table) against the builder's work/digests/<seed>__<root>.json,
and the network checksum of my record against the builder's record.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
BUILD, MINE = STAGE / "build", STAGE / "verify" / "work" / "rebuild"
ROOTS = ("U", "S", "Bs")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    out: dict = {"files": {}, "digests": {}, "networks": {}}
    total = same = 0
    different, missing = [], []
    for base in ("sets", "work/r2"):
        for root in ROOTS:
            here = MINE / base / root
            if not here.exists():
                continue
            for p in sorted(here.rglob("*.png")):
                rel = p.relative_to(MINE)
                other = BUILD / rel
                total += 1
                key = f"{base}/{root}/{p.name.split('_')[0]}"
                row = out["files"].setdefault(key, {"files": 0, "same": 0})
                row["files"] += 1
                if not other.exists():
                    missing.append(str(rel))
                elif sha(p) == sha(other):
                    same += 1
                    row["same"] += 1
                else:
                    different.append(str(rel))
    out.update(files_compared=total, files_same=same, different=different, missing_at_the_builder=missing)
    # the eyes: my whole runs against the builder's develop-once-close-thrice
    grown = STAGE / "verify" / "work" / "grown"
    for p in sorted(grown.glob("*__patched.json")):
        seed, variant, _ = p.stem.split("__")
        mine = json.loads(p.read_text())
        theirs_path = BUILD / "work" / "digests" / f"{seed}__{variant}.json"
        if not theirs_path.exists():
            out["digests"][f"{seed}__{variant}"] = "the builder has no digest"
            continue
        theirs = json.loads(theirs_path.read_text())
        row = {}
        for part in ("state", "nodes"):
            a, b = mine[part], theirs[part]
            keys = sorted(set(a) | set(b))
            differ = [k for k in keys if a.get(k) != b.get(k)]
            row[part] = {"leaves_mine": len(a), "leaves_builder": len(b), "differ": len(differ), "which": differ[:12]}
        row["params_same"] = mine["params"] == theirs["params"]
        row["steps"] = [mine["steps"], theirs["steps"]]
        out["digests"][f"{seed}__{variant}"] = row
    for root in ROOTS:
        for p in sorted((MINE / "work" / "records" / root).glob("net_units_*.json")) if (MINE / "work" / "records" / root).exists() else []:
            mine = json.loads(p.read_text())
            theirs = json.loads((BUILD / "work" / "records" / root / p.name).read_text())
            out["networks"][f"{root}/{p.stem}"] = {"content_sha256_same": mine["content_sha256"] == theirs["content_sha256"], "segments": [mine["segments"], theirs["segments"]],
                                                   "prototype_files_same": mine["prototype_files_sha256"] == theirs["prototype_files_sha256"]}
    (STAGE / "verify" / "work" / "v_bytes.json").write_text(json.dumps(out, indent=1))
    print(f"files compared {total}: the same bytes {same}, different {len(different)}, missing at the builder {len(missing)}")
    for k, v in out["files"].items():
        print(f"  {k}: {v['same']} of {v['files']}")
    for k, v in out["digests"].items():
        print("  digest", k, v if isinstance(v, str) else {p: (v[p]["leaves_mine"], v[p]["leaves_builder"], v[p]["differ"], v[p]["which"][:4]) for p in ("state", "nodes")}, "" if isinstance(v, str) else v["params_same"])
    for k, v in out["networks"].items():
        print("  network", k, v)
    if different:
        print("DIFFERENT:", different[:20])
    return 0


if __name__ == "__main__":
    sys.exit(main())
