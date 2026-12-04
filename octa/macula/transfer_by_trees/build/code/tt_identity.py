"""Is what this pipeline writes for an eye of the copied sets the stored file, byte for byte?

    /opt/vev/bin/python -I -B code/tt_identity.py SEED [SEED ...]      -> work/identity_with_the_copied_sets.json

Root "checkU": eyes of the copied sets (6301 to 6324 were grown on the pinned engine) grown again by the patched copy at
its defaults and taken through tt_network.py and tt_render.py. Compared, file by file and byte by byte: the pictures of
the three slabs with round 2's r2_units_all_*, round 2's own labels, the four copied sets of the grader stage (pictures
and every label), and the checksum of what the renderer reads of the network with round 2's record.
"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tt_paths as tp

ROOT = "checkU"
out = {}
bad = 0
for seed in map(int, sys.argv[1:]):
    rows = {}
    mine = json.loads((tp.WORK / "records" / ROOT / f"net_units_{seed}.json").read_text())
    theirs = json.loads((tp.R2 / "work" / "records" / f"net_units_{seed}.json").read_text())
    rows["network: checksum of what the renderer reads"] = dict(same=mine["content_sha256"] == theirs["content_sha256"], files=1)
    rows["network: checksums of the prototype's files"] = dict(same=mine["prototype_files_sha256"] == theirs["prototype_files_sha256"], files=len(mine["prototype_files_sha256"]))
    pairs = []
    for slab in ("svc", "inner", "dvc"):
        name = f"r2_units_all_{slab}"
        pairs.append((f"pictures and round 2's labels, {name}", tp.WORK / "r2" / ROOT / name, tp.R2 / name))
    for name in tp.SETS_OF:
        pairs.append((f"copied set {name}", tp.SETS / ROOT / name, tp.GRADER / "sets" / name))
    for title, a, b in pairs:
        files = sorted(p.relative_to(a) for p in a.rglob(f"e{seed}_a*.png"))
        theirs_n = len(list(b.rglob(f"e{seed}_a*.png")))
        differ = [str(f) for f in files if not (b / f).exists() or (a / f).read_bytes() != (b / f).read_bytes()]
        rows[title] = dict(same=not differ and len(files) == theirs_n and len(files) > 0, files=len(files), files_of_the_stored_set=theirs_n, differ=differ[:6])
    out[str(seed)] = rows
    for title, row in rows.items():
        bad += 0 if row["same"] else 1
        print(f"eye {seed}: {title}: {'the same' if row['same'] else 'DIFFERENT'} ({row['files']} files)" + (f" {row.get('differ')}" if not row["same"] else ""))
path = tp.WORK / "identity_with_the_copied_sets.json"
known = json.loads(path.read_text()) if path.exists() else {}
known.update(out)
path.write_text(json.dumps(known, indent=1))
print("comparisons that differ:", bad)
sys.exit(1 if bad else 0)
