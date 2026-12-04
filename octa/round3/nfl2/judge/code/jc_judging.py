"""The amount of the bed eye by eye, all eighteen eyes: what stands (jm_bed.py on my builds) over what rule 2.2 asks (jm_expect.py,
computation A: the prototype's layer model as the bed reads it), in the ring 0.5 to 1.4 mm, by side, in the inner ring 0.75 to
1.00 mm and in the window at 2 mm nasal; the avascular zone's area (the outline in the description of the network); the nearest
piece of the bed to the foveal centre; the record's made over asked.      python jc_judging.py OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
W = J / "work"
load = lambda p: json.loads(p.read_text()) if p.exists() else None
expect = {}
for f in ("expect_8.json", "expect_judging.json"):
    expect.update(load(W / "expect" / f) or {})
rows = {}
LPA = "length per area (mm/mm2)"
for e in list(range(6001, 6009)) + [6101, 6102, 6103, 6104, 6701, 6702, 6801, 6802, 6803, 6804]:
    b3, b4, ends, desc, ex = load(W / "bed" / f"now_{e}_fovea3.json"), load(W / "bed" / f"now_{e}_m4.json"), load(W / "ends" / f"now_{e}_fovea3.json"), load(J / "nets" / "nfl2" / f"{e}_fovea3.json"), expect.get(str(e))
    r = {"judging eye": e > 6008}
    if desc:
        out = np.asarray(desc.get("avascular_zone_outline_mm") or [], float)
        if out.ndim == 2 and len(out) > 2:
            xs, ys = out[:, 0], out[:, 1]
            r["zone area (mm2)"] = float(0.5 * abs(np.dot(xs, np.roll(ys, -1)) - np.dot(ys, np.roll(xs, -1))))
        r["zone, innermost (mm)"] = desc.get("avascular_zone_innermost_mm")
        r["density"] = (desc.get("traits") or {}).get("density"); r["nfl_scale"] = (desc.get("traits") or {}).get("nfl_scale")
        r["made over asked (record, what is saved)"] = (((desc.get("growth") or {}).get("nfl") or {}).get("length_in_what_is_saved_step_by_step") or {}).get("bed_made_over_asked")
    for label, key in (("ring 0.5 to 1.4 mm", "ring 0.5 to 1.4 mm"), ("nasal", "ring, nasal"), ("temporal", "ring, temporal"), ("superior", "ring, superior"), ("inferior", "ring, inferior"), ("ring 0.75 to 1.00 mm", "ring 0.75 to 1.00 mm"), ("ring 1.00 to 1.25 mm", "ring 1.00 to 1.25 mm")):
        made = None if not b3 else b3[LPA]["bed"].get(key); asked = None if not ex else ex["A"].get(key)
        r[label] = dict(stands=made, asked=asked, ratio=None if made is None or not asked else made / asked)
    wk = "window 1 x 1 mm at (2, 0)"
    made = None if not b4 else b4[LPA]["bed"].get(wk); asked = None if not ex else ex["A"].get(wk)
    r["window at 2 mm nasal"] = dict(stands=made, asked=asked, ratio=None if made is None or not asked else made / asked)
    if ends:
        r["nearest piece of the bed to the foveal centre (mm)"] = (ends.get("distance from the foveal centre (mm)") or {}).get("nearest piece")
        r["ends per mm2"] = (ends.get("ends") or {}).get("per mm2")
    rows[e] = r
f = lambda v, dg=2: "-" if v is None else f"{v:.{dg}f}"
c = lambda d: "-" if d is None or d["stands"] is None else f"{d['stands']:.2f} / {f(d['asked'])} = {f(d['ratio'])}"
print("| eye | density; layer scale | zone area mm2 | ring 0.5 to 1.4: stands / asked = ratio | nasal | temporal | inner ring 0.75 to 1.00 | window at 2 mm nasal | made over asked (record) | nearest piece mm |")
print("|---|---|---|---|---|---|---|---|---|---|")
for e, r in rows.items():
    print("|", e, "|", f(r.get("density"), 3), ";", f(r.get("nfl_scale"), 3), "|", f(r.get("zone area (mm2)"), 3), "|", c(r["ring 0.5 to 1.4 mm"]), "|", c(r["nasal"]), "|", c(r["temporal"]), "|", c(r["ring 0.75 to 1.00 mm"]), "|", c(r["window at 2 mm nasal"]), "|",
          f(r.get("made over asked (record, what is saved)"), 3), "|", f(r.get("nearest piece of the bed to the foveal centre (mm)"), 3), "|")
def stat(key, eyes, sub="ratio"):
    v = [rows[e][key][sub] for e in eyes if rows[e][key][sub] is not None]
    return None if not v else dict(n=len(v), mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, least=float(min(v)), most=float(max(v)))
dev, jud = list(range(6001, 6009)), [6101, 6102, 6103, 6104, 6701, 6702, 6801, 6802, 6803, 6804]
summary = {g: {k: {"ratio": stat(k, eyes), "stands": stat(k, eyes, "stands"), "asked": stat(k, eyes, "asked")} for k in ("ring 0.5 to 1.4 mm", "nasal", "temporal", "ring 0.75 to 1.00 mm", "window at 2 mm nasal")} for g, eyes in (("development eyes", dev), ("judging eyes", jud))}
print()
for g, s in summary.items():
    print(f"**{g}**, what stands over what is asked, mean (least to most; eyes): " + "; ".join(f"{k} {v['ratio']['mean']:.2f} ({v['ratio']['least']:.2f} to {v['ratio']['most']:.2f}; {v['ratio']['n']}), standing {v['stands']['mean']:.2f} +- {v['stands']['sd']:.2f} mm/mm2" for k, v in s.items() if v["ratio"] is not None) + ".")
    print()
Path(sys.argv[1]).write_text(json.dumps({"rows": rows, "summary": summary}, indent=1) + "\n")
