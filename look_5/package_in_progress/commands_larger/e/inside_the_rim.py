"""inside_the_rim.py [--json OUT]: of the eleven fields of 3 mm at the fovea that the documents are measured on: how much of the intermediate bed lies inside the rim of the dark middle
of the deep slab (nearer to the fovea than the innermost piece of the deep bed in the same 5 degrees) and how much of that the deep slab of plex_3mm_matched holds; and how wide the
capillaries of the three beds are."""
import json, sys
from pathlib import Path
import numpy as np
np.seterr(all="raise")
from vivarium_eye_vessels.octa import presets
from vivarium_eye_vessels.octa.surfaces import from_layer_grid, slab_bounds
from vivarium_eye_vessels.retina import interchange
EYES = ("11", "12", "2001", "2002", "2003", "2004", "2005", "2006", "2007", "2008", "6001")
LOWER = presets.PRESETS["plex_3mm_matched"].slabs["deep"]
out = {}
for eye in EYES:
    nodes, seg, meta, grid = interchange.load(f"/dev/shm/mend_i/nets3/{eye}_fovea3mm")
    at = nodes[["x", "y", "depth"]].to_numpy(float); a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    plane = np.hypot(*(at[a] - at[b])[:, :2].T); space = np.sqrt(((at[a] - at[b]) ** 2).sum(1)); mid = 0.5 * (at[a] + at[b])
    bed, kind, rad = (seg[n].to_numpy() for n in ("bed", "kind", "radius")); r = np.hypot(mid[:, 0], mid[:, 1])
    part = np.floor((np.arctan2(mid[:, 1], mid[:, 0]) + np.pi) / (2 * np.pi) * 72).astype(int) % 72
    rim = np.full(72, np.inf); np.minimum.at(rim, part[bed == 3], r[bed == 3])
    top, bottom = slab_bounds(from_layer_grid(grid), LOWER, mid[:, 0], mid[:, 1])
    first, last = np.ceil((top - 2.5) / 5.0), np.ceil((bottom - 2.5) / 5.0) - 1
    low, high = np.floor(1e3 * (mid[:, 2] - rad) / 5.0), np.floor(1e3 * (mid[:, 2] + rad) / 5.0)
    held = np.maximum(first, low) <= np.minimum(last, high)
    inside = (bed == 2) & (r < rim[part])
    o = {"inside_mm": float(plane[inside].sum()), "held_mm": float(plane[inside & held].sum()), "of_the_bed_mm": float(plane[bed == 2].sum())}
    for n, name in ((1, "superficial"), (2, "intermediate"), (3, "deep"), (4, "between")):
        of = (bed == n) & (kind == 3); d, l = 2e3 * rad[of], space[of]; order = np.argsort(d); c = np.cumsum(l[order]) / l.sum()
        o[name] = {"below_3": float(l[d < 3].sum() / l.sum()), "below_2": float(l[d < 2].sum() / l.sum()), "below_1": float(l[d < 1].sum() / l.sum()), "median": float(d[order][np.searchsorted(c, 0.5)]), "least": float(d.min()), "p5": float(d[order][np.searchsorted(c, 0.05)]), "p95": float(d[order][np.searchsorted(c, 0.95)])}
    of = kind == 3; d, l = 2e3 * rad[of], space[of]; o["all"] = {"below_3": float(l[d < 3].sum() / l.sum()), "least": float(d.min())}
    out[eye] = o; print(eye, {k: round(v, 3) for k, v in o.items() if not isinstance(v, dict)}, {n: round(o[n]["below_3"], 3) for n in ("superficial", "intermediate", "deep", "between", "all")}, {n: round(o[n]["median"], 2) for n in ("superficial", "intermediate", "deep", "between")}, flush=True)
f = lambda g: (lambda v: f"{np.median(v):.3f} ({min(v):.3f} to {max(v):.3f})")([g(o) for o in out.values()])
print("inside the rim, mm:", f(lambda o: o["inside_mm"]), "| held by the deep slab, mm:", f(lambda o: o["held_mm"]), "| share:", f(lambda o: o["held_mm"] / o["inside_mm"]), "| of the whole bed inside:", f(lambda o: o["inside_mm"] / o["of_the_bed_mm"]))
for n in ("superficial", "intermediate", "deep", "between"): print(n, {k: f(lambda o: o[n][k]) for k in ("below_3", "below_2", "below_1", "median", "least", "p5", "p95")})
print("all capillaries", {k: f(lambda o: o["all"][k]) for k in ("below_3", "least")})
if "--json" in sys.argv: Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(out, indent=1))
