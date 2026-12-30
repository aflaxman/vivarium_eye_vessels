"""slab_shares.py NET.pkl ... : what share of the length of every bed the two single slabs hold (docs/model.md, 13.10), on saved
networks of fields of 3 mm at the fovea, under plex_3mm_matched and plex_3mm_export: the length in space at which a depth cell of
5 um that the lumen reaches has its centre in the slab; the same by the distance from the fovea; and the intermediate bed in the
superficial slab with the two slabs cut elsewhere."""
import dataclasses, pickle, sys
from pathlib import Path
import numpy as np
from vivarium_eye_vessels.octa import presets, surfaces

CELL = 5.0
BEDS = {"intermediate": 2, "deep": 3}
CUTS = (10, 16, 21, 23, 25)
RINGS = ((0.0, 0.45), (0.45, 0.8), (0.8, 1.2), (1.2, 9.0))
found = {}


def held(z, r, top, end):
    low, high = np.floor((z - r) / CELL), np.floor((z + r) / CELL)
    first, last = np.ceil(top / CELL - 0.5), np.ceil(end / CELL - 0.5) - 1
    return (np.maximum(low, first) <= np.minimum(high, last)) & (last >= first)


for path in sys.argv[1:]:
    nd, sg, meta, grid = pickle.loads(Path(path).read_bytes())
    layers = surfaces.from_layer_grid(grid)
    x, y, z = (nd[k].to_numpy(dtype=float) for k in ("x", "y", "depth"))
    a, b = sg["a"].to_numpy(), sg["b"].to_numpy()
    long = 1000 * np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    flat = 1000 * np.hypot(x[a] - x[b], y[a] - y[b])
    parts = np.maximum(1, np.ceil(long / 5.0)).astype(int)
    row = np.repeat(np.arange(len(a)), parts)
    at = np.concatenate([(np.arange(n) + 0.5) / n for n in parts])
    mx, my = x[a][row] + at * (x[b] - x[a])[row], y[a][row] + at * (y[b] - y[a])[row]
    mz = 1000 * (z[a][row] + at * (z[b] - z[a])[row])
    um, r = (long / parts)[row], 1000 * sg["radius"].to_numpy()[row]
    bed, kind = sg["bed"].to_numpy()[row], sg["kind"].to_numpy()[row]
    cx, cy = meta["field"]["centre"]
    # the field proper alone: a piece of the margin can reach beyond the grid of the layers
    proper = (abs(mx - cx) <= 1.5) & (abs(my - cy) <= 1.5)
    mx, my, mz, um, r, bed, kind = (v[proper] for v in (mx, my, mz, um, r, bed, kind))
    inside = np.ones(len(mx), dtype=bool)
    far = np.hypot(mx, my)
    said = found.setdefault(Path(path).stem, {})
    for name in ("plex_3mm_matched", "plex_3mm_export"):
        slabs = presets.PRESETS[name].slabs
        cells = {}
        for slab in ("superficial", "deep"):
            top, end = surfaces.slab_bounds(layers, slabs[slab], mx, my)
            cells[slab] = held(mz, r, top, end)
            if slab == "superficial":
                bottom = end
            else:
                under = top
        both = cells["superficial"] & cells["deep"]
        for what, code in BEDS.items():
            k = inside & (bed == code)
            said[name, what] = [100 * um[k & c].sum() / um[k].sum() for c in (cells["superficial"], cells["deep"], both)]
            for lo, hi in RINGS:
                q = k & (far >= lo) & (far < hi)
                if um[q].sum() > 0:
                    said[name, what, lo] = [100 * um[q & cells[s]].sum() / um[q].sum() for s in ("superficial", "deep")]
        k = inside & (bed == -1) & (kind == 3) if (bed == -1).any() else inside & ~np.isin(bed, (0, 1, 2, 3)) & (kind == 3)
        if k.any():
            said[name, "between"] = [100 * um[k & c].sum() / um[k].sum() for c in (cells["superficial"], cells["deep"], both)]
        k1 = inside & np.isin(bed, (0, 1))
        said[name, "upper beds"] = [100 * um[k1 & c].sum() / um[k1].sum() for c in (cells["superficial"], cells["deep"], both)]
        for lo, hi in RINGS:
            g = np.stack(np.meshgrid(np.linspace(-1.5, 1.5, 121), np.linspace(-1.5, 1.5, 121)), -1).reshape(-1, 2)
            q = (np.hypot(*g.T) >= lo) & (np.hypot(*g.T) < hi)
            thick = []
            for slab in ("superficial", "deep"):
                top, end = surfaces.slab_bounds(layers, slabs[slab], g[q, 0], g[q, 1])
                thick.append(float(np.mean(end - top)))
            said[name, "thick", lo] = thick
    rule = presets.PRESETS["plex_3mm_matched"].slabs["superficial"]
    for cut in CUTS:
        other = dataclasses.replace(rule, bottom=(rule.bottom[0], -float(cut)))
        top, end = surfaces.slab_bounds(layers, other, mx, my)
        k = inside & (bed == 2)
        said["cut", cut] = [100 * um[k & held(mz, r, top, end)].sum() / um[k].sum()]
    code = sg["bed"].to_numpy()
    k = (code == -1) if (code == -1).any() else ~np.isin(code, (0, 1, 2, 3))
    k &= sg["kind"].to_numpy() == 3
    said["flat share of the vessels between"] = [100 * flat[k].sum() / long[k].sum()] if k.any() else [np.nan]
    print(Path(path).stem, "read", flush=True)

keys = []
for said in found.values():
    keys += [k for k in said if k not in keys]
for key in keys:
    v = np.array([said[key] for said in found.values() if key in said])
    print(str(key).ljust(52), " | ".join(f"{np.median(c):6.1f} ({c.min():.1f} to {c.max():.1f})" for c in v.T), " n", len(v))
