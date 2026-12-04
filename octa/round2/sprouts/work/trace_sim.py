"""The matched measures on drawings of simulated superficial beds: 0.9 mm regions at the fovea and 1 mm from it."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import numpy as np
from PIL import Image
import trace_measure as TM
import renderlib as RL
W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/"
pattern = sys.argv[1]            # e.g. nets/{seed}_cur
name = sys.argv[2]               # label of the result file
pen = float(sys.argv[3]) if len(sys.argv) > 3 else 1.35
seeds = list(range(6001, 6009))
rows, masks = {}, {}
for seed in seeds:
    nodes, seg, meta, layers = RL.load(W + pattern.format(seed=seed))
    for tag, c in (("fovea", (0.0, 0.0)), ("nasal", (1.0, 0.0)), ("temporal", (-1.0, 0.0)), ("superior", (0.0, 1.0)), ("inferior", (0.0, -1.0))):
        m = TM.drawn_mask(nodes, seg, layers, c, pen_px=pen, beds=(0, 1))
        rows[f"{seed}_{tag}"] = TM.measure_mask(m)
        masks[f"{seed}_{tag}"] = m
real = json.load(open(W + "trace_real.json"))
s_para = TM.summarise([r for k, r in rows.items() if not k.endswith("fovea")])
s_zone = TM.summarise([r for k, r in rows.items() if k.endswith("fovea")])
print(f"{name}: pen {pen} px")
for title, s, ref in (("regions 1 mm from the fovea, against traced regions without a zone", s_para, real["without_zone"]), ("regions at the fovea, against traced regions with a zone", s_zone, real["with_zone"])):
    print(title)
    for k, v in s.items():
        r = ref.get(k)
        flag = ""
        if r:
            flag = "ok" if r["q1"] <= v["median"] <= r["q3"] else ("near" if min(abs(v["median"] - r["q1"]), abs(v["median"] - r["q3"])) <= (r["q3"] - r["q1"]) else "OFF")
        print(f"   {k:42s} {v['median']:10.3f} ({v['q1']:.3f} to {v['q3']:.3f})   traced {r['median']:10.3f} ({r['q1']:.3f} to {r['q3']:.3f})  {flag}" if r else f"   {k:42s} {v['median']:10.3f}")
json.dump({"per_region": rows, "para": s_para, "fovea": s_zone, "pen_px": pen}, open(W + f"trace_sim_{name}.json", "w"), indent=1)
# a sheet of masks: four of mine beside four traced ones
def tile(m, z=4):
    return np.kron(m.astype(np.uint8) * 255, np.ones((z, z), np.uint8))
tm = TM.traced_masks()
mine = [masks[f"{s}_{t}"] for s, t in ((6001, "nasal"), (6002, "superior"), (6003, "temporal"), (6004, "inferior"), (6001, "fovea"), (6002, "fovea"))]
theirs = [tm[k] for k in ("5", "9", "14", "20", "1", "13")]
gap = np.full((91 * 4, 8), 90, np.uint8)
top = np.hstack(sum([[tile(m), gap] for m in mine], [])[:-1])
bot = np.hstack(sum([[tile(m), gap] for m in theirs], [])[:-1])
Image.fromarray(np.vstack([top, np.full((8, top.shape[1]), 90, np.uint8), bot])).save(W + f"look/trace_{name}.png")
