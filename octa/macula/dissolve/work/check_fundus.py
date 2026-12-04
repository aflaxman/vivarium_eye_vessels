"""The node table is not changed, and every vessel a fundus photograph shows keeps course and lumen.

    ../py.sh work/check_fundus.py 6001 6002 ...
For every eye: (1) the node table before and after dissolve.apply is the same object content (checksum of its
arrays); (2) every row whose lumen in an eye of average calibre is 23.5 um or more is a kept row of the drawn
table with the same place, radius, type and flow, hanging on the same parent; (3) no piece of a stem is wider
than the row of the node table on whose segment it lies; (4) statistics of the stems."""
import hashlib, json, sys
import numpy as np
import dissolve
import layers as L
from grow import grown

def digest(table):
    h = hashlib.sha256()
    for c in table.columns:
        h.update(np.ascontiguousarray(table[c].to_numpy()).tobytes())
    return h.hexdigest()

out = {}
for seed in map(int, sys.argv[1:]):
    state, table = grown(seed)
    traits = L.eye_traits(seed, state["anat"])
    before = digest(table)
    drawn = dissolve.apply(table, traits)
    after = digest(table)
    eye = table.attrs["anat"]["eye"]
    x, y, par, rad, vt, fl = (table[k].to_numpy() for k in ("x", "y", "parent", "radius", "vtype", "flow"))
    trait = np.where(vt == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    avg = np.where(par >= 0, 2000 * rad / trait, np.inf)
    shown = np.flatnonzero((par >= 0) & (avg >= 23.5))
    dx, dy, dpar, drad, dvt, dfl, stem, origin = (drawn[k].to_numpy() for k in ("x", "y", "parent", "radius", "vtype", "flow", "stem", "origin"))
    kept_rows = np.flatnonzero(~stem)
    where = np.full(len(table), -1); where[origin[kept_rows]] = kept_rows
    ok_there = where[shown] >= 0
    k = where[shown][ok_there]; s = shown[ok_there]
    same = (dx[k] == x[s]) & (dy[k] == y[s]) & (drad[k] == rad[s]) & (dvt[k] == vt[s]) & (dfl[k] == fl[s]) & (origin[dpar[k]] == par[s])
    wider = int((drad[stem] > rad[origin[stem]] * (1 + 1e-12)).sum())
    has = dpar >= 0
    seg = np.zeros(len(dx)); seg[has] = np.hypot(dx[has] - dx[dpar[has]], dy[has] - dy[dpar[has]])
    out[seed] = {
        "node table unchanged by apply": before == after,
        "rows of 23.5 um and more (average lumen)": int(len(shown)),
        "of them kept": int(ok_there.sum()),
        "of them with the same place, radius, type, flow and parent": int(same.sum()),
        "stem pieces wider than the node table's row": wider,
        "rows of the node table": int(len(table)), "kept rows": int((~stem).sum()), "stems": drawn.attrs["dissolve"]["stems"], "nodes of stems": int(stem.sum()),
        "length of stems in the eye (mm)": round(float(seg[stem].sum()), 1), "length of the node table's rows that are not kept (mm)": round(float(np.hypot(x - x[np.maximum(par, 0)], y - y[np.maximum(par, 0)])[(par >= 0) & (where < 0)].sum()), 1),
    }
    print(seed, json.dumps(out[seed]))
open(__file__.replace("check_fundus.py", "out/check_fundus.json"), "w").write(json.dumps(out, indent=1) + "\n")
