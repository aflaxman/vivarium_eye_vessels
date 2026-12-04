"""A first build with the new bed: the record of the bed, the cost, and the other beds against the build without bed 0."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
import assemble as A
import same_tissue as ST

W = Path(__file__).resolve().parent / "tmp"
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 6001
side = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0
cx, cy = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0.0, 0.0)
name = sys.argv[5] if len(sys.argv) > 5 else f"new{seed}"
t = time.time()
res = A.make(seed, (cx, cy), side, 0.4, prefix=str(W / name))
print("seconds", round(time.time() - t, 1), res["meta"]["seconds"], "peak MB", res["meta"]["peak_memory_mb"])
print(json.dumps(res["meta"]["growth"]["nfl"], indent=1))
seg = res["segments"]
print(seg.groupby(["bed", "role"]).size().to_dict())
old = W / f"nobed{seed}"
if side == 3.0 and (cx, cy) == (0.0, 0.0) and Path(str(old) + ".json").exists():
    r = ST.compare(str(W / name), str(old), "saved")
    for way in ("a_in_b", "b_in_a"):
        q = r[way]
        print(way, "pieces", q["pieces"], "without", q["without_the_same_piece"], "lumen", q["with_another_lumen"], "label", q["with_another_kind_bed_or_role"],
              {k: (v["pieces"], v["without"]) for k, v in q["by_bed (pieces that are not drawn)"].items()}, q["drawn_vessels"])
