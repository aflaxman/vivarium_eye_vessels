"""Experiment 1 (log): (a) the unchanged copy of the prototype gives the delivered bytes of eye 6001 at 3 mm;
(b) the same build with round 1's bed of the nerve fibre layer left out: which pieces of the other beds differ
from the delivered network (the old bed was part of the graph when vessels on no way were taken out)."""
import hashlib, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
import assemble as A
import field as F
import same_tissue as ST

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
DEL = f"{S}/octa/round3/combined/networks/eye%d_3mm_fovea"
W = Path(__file__).resolve().parent / "tmp"
W.mkdir(exist_ok=True)
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 6001
mode = sys.argv[2] if len(sys.argv) > 2 else "both"

def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

out = {}
if mode in ("both", "same"):
    t = time.time()
    A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=str(W / f"base{seed}"))
    out["seconds_unchanged"] = round(time.time() - t, 1)
    out["same_bytes_as_delivered"] = {s: md5(str(W / f"base{seed}") + s) == md5(DEL % seed + s) for s in ("_nodes.parquet", "_segments.parquet", "_layers.npz")}
if mode in ("both", "nobed"):
    F._radial_capillaries = lambda *a, **k: 0
    t = time.time()
    A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=str(W / f"nobed{seed}"))
    out["seconds_without_bed0"] = round(time.time() - t, 1)
    r = ST.compare(str(W / f"nobed{seed}"), DEL % seed, "saved")
    for way in ("a_in_b", "b_in_a"):
        q = r[way]
        out[way] = dict(pieces=q["pieces"], without=q["without_the_same_piece"], lumen=q["with_another_lumen"], label=q["with_another_kind_bed_or_role"],
                        by_bed={k: (v["pieces"], v["without"]) for k, v in q["by_bed (pieces that are not drawn)"].items()}, drawn=q["drawn_vessels"],
                        examples=q.get("examples (x, y, bed, role, um inside)"))
print(json.dumps(out, indent=1))
