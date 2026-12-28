"""build_watched.py OUT EYE[,EYE] : what rows_now.py build does (the field of 3 mm at the fovea of every eye, with side trees ->
OUT/net_EYE.pkl), and beside it what no network says -> OUT/watched_EYE.json: how wide the four factors alone would make the vessels of
the two deeper beds in what is saved (before deep_held_um holds them), and what share of the field proper outside the inner edge of
the deep bed's lines drains to a crown. On the tree of PYTHONPATH.
    build_watched.py far OUT EYE X Y SIDE : the same for another field -> OUT/far_EYE_X_Y.json, without the network"""
import dataclasses, json, os, pickle, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_now
from vivarium_eye_vessels.retina import capillaries, downhill

seen, before, along = {}, downhill.towards_the_feet, capillaries._wider_along_the_way


def flow_of(side, first, shape, x, y, parent, outside, rule):
    flow = before(side, first, shape, x, y, parent, outside, rule)
    seen["flow"] = (side, first, shape, flow.drains, flow.runs, outside)
    return flow


def lumens(build, label, bed):
    bed = along(build, label, bed)
    seen[int(label)] = (np.array(bed.x), np.array(bed.y), np.array(bed.a), np.array(bed.b), np.array(bed.radius))
    return bed


downhill.towards_the_feet, capillaries._wider_along_the_way = flow_of, lumens


def said(centre, half, margin=0.4):
    out = {}
    for label in (2, 3):
        if label not in seen: continue
        x, y, a, b, r = seen[label]
        far = half + margin
        saved = (np.abs(0.5 * (x[a] + x[b]) - centre[0]) <= far) & (np.abs(0.5 * (y[a] + y[b]) - centre[1]) <= far)
        long, wide = np.hypot(x[a] - x[b], y[a] - y[b])[saved], 2000.0 * r[saved]
        if not len(long): continue  # no vessel of this bed stands there
        out[f"bed {label}"] = dict(least=float(wide.min()), most=float(wide.max()), below_3=float(long[wide < 3].sum() / long.sum()), above_12=float(long[wide > 12].sum() / long.sum()))
    if "flow" in seen:
        side, first, shape, drains, runs, outside = seen["flow"]
        x, y = (side * (k + np.arange(n) + 0.5) for k, n in zip(first, shape))
        field = (np.abs(x - centre[0]) <= half)[:, None] & (np.abs(y - centre[1]) <= half)[None, :]
        x, y = np.meshgrid(x, y, indexing="ij")
        if outside is not None: field = field & (outside(x, y) > 0)
        out["drains"] = float(drains[field].mean()); out["cells"] = int(field.sum()); out["runs"] = float(runs[field].mean())
    return out


if __name__ == "__main__":
    if sys.argv[1] == "far":
        out, e, x, y, side = Path(sys.argv[2]), int(sys.argv[3]), *(float(v) for v in sys.argv[4:7])
        out.mkdir(parents=True, exist_ok=True); path = out / f"far_{e}_{x:g}_{y:g}.json"
        if not path.exists():
            t = time.time(); state, nodes = rows_now.eye(e)
            capillaries.network(state, nodes, (x, y), side, {"side_trees": 1})
            path.write_text(json.dumps(said((x, y), 0.5 * side))); print("far", e, x, y, round(time.time() - t), "s", path.read_text(), flush=True)
        sys.exit()
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for e in map(int, sys.argv[2].split(",")):
        if (out / f"net_{e}.pkl").exists(): continue
        seen.clear(); rows_now.build(out, e)
        (out / f"watched_{e}.json").write_text(json.dumps(said((0.0, 0.0), 1.5))); print(e, (out / f"watched_{e}.json").read_text(), flush=True)
