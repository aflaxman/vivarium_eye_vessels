"""A trial: the deep bed of a finished network laid in lines from its feeding points to its collecting venules, and the deep picture of that.
python deep_lines.py VARIANTS.json EYE[,EYE...] OUT_FOLDER"""
import dataclasses, json, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_b", str(Path(__file__).resolve().parent)]
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from vivarium_eye_vessels.retina import beds, interchange, lines, tissue
import deep_noise as d
from PIL import Image
NOW = {"offset": 0.02, "scale": 0.038, "corr_fast_px": 0.80, "corr_slow_px": 0.64, "top": 16.0, "gain": 1.0, "residue": 0.08}  # looks_max as in the preset


def relaid(net, seed, length=24.0, arms=True, side=1.75, point=0.004, stars=False, star=0.005, share=1.0, foot=0.005, hubs=None, edge_shift=0.0, edge_rough=0.0, edge_wide=0.0, **rule):
    nd, sg, meta, grid = net; x, y, z = (nd[c].to_numpy(float) for c in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); role, bed = sg["role"].to_numpy(), sg["bed"].to_numpy()
    old = (bed == 3) & np.isin(role, (7, 9)); on3 = np.unique(np.r_[a[old], b[old]]); tree = cKDTree(np.c_[x[on3], y[on3]])
    depth = lambda u, v: z[on3][tree.query(np.c_[np.ravel(u), np.ravel(v)], k=6)[1]].mean(1).reshape(np.shape(u))
    r, t = np.hypot(x[on3], y[on3]), np.arctan2(y[on3], x[on3]); turns = 36; edge = np.array([np.percentile(r[np.abs((t - q + np.pi) % (2 * np.pi) - np.pi) < 0.2], 1.0) for q in np.linspace(-np.pi, np.pi, turns, endpoint=False)]); edge = np.convolve(np.r_[edge[-2:], edge, edge[:2]], np.ones(5) / 5, "valid")
    if edge_shift or edge_rough or edge_wide:
        rng = np.random.default_rng([int(seed), 31]); q = np.linspace(-np.pi, np.pi, turns, endpoint=False); wave = sum(rng.normal() * np.cos(j * q) / j + rng.normal() * np.sin(j * q) / j for j in (2, 3, 4, 5, 6, 7)); edge = (edge + edge_shift + edge_rough * wave / 0.72) * (1.0 + edge_wide * np.cos(2 * q))
    outside = lambda u, v: np.hypot(u, v) - np.interp(np.arctan2(v, u), np.r_[np.linspace(-np.pi, np.pi, turns, endpoint=False), np.pi], np.r_[edge, edge[0]])
    keep = ~old if arms else ~(old | ((bed == 3) & np.isin(role, (2, 3))))
    radius = sg["radius"].to_numpy(float).copy(); lie = keep & (bed == 3); banks = {}
    if stars:  # every collecting venule a point: the foot of the venule that goes up from it; its own pieces and the arms go
        up = (bed == 4) & (role == 5); feet = np.intersect1d(np.r_[a[up], b[up]], np.r_[a[(bed == 3) & (role == 6)], b[(bed == 3) & (role == 6)]]); keep = ~(old | ((bed == 3) & np.isin(role, (2, 3, 6)))); lie = np.zeros(len(a), bool)
        feet = feet[np.random.default_rng([seed, 991]).random(len(feet)) < share] if share < 1 else feet
        banks = {n: (star, 2) for n in feet}; low = up & (np.maximum(z[a], z[b]) > np.r_[depth(x[a], y[a])] - 0.030); radius[low] = np.minimum(radius[low], foot)
        gone = up & ~np.isin(a, feet) & ~np.isin(b, feet) if share < 1 else np.zeros(len(a), bool)
    for i in np.flatnonzero(lie):
        for n in (a[i], b[i]):
            banks[n] = (max(banks.get(n, (0, 0))[0], sg["radius"].iat[i]), int(sg["kind"].iat[i]))
    ends = np.flatnonzero((bed == 4) & (role == 4)); count = np.bincount(np.r_[a[keep], b[keep]], minlength=len(x))
    for i in ends:  # the lower end of an arteriole between beds that lies at the deep bed
        n = a[i] if z[a[i]] > z[b[i]] else b[i]
        if n not in banks and abs(z[n] - depth(x[n : n + 1], y[n : n + 1])[0]) < 0.012:
            banks[n] = (point, 0 if stars else 1)
    at = np.array(sorted(banks)); kind = np.array([banks[n][1] for n in at]); rad = np.array([banks[n][0] for n in at]); zero = np.zeros(len(at))
    way_x, way_y = zero.copy(), zero.copy(); zs = z[at]; xs, ys = x[at], y[at]; trees = None; lumen = 2 * np.median(sg["radius"].to_numpy()[old]) / 1.06
    if hubs is not None:  # small trees about the hubs; the hubs come first among their nodes
        from hubs3 import trees as grow_trees
        h = np.flatnonzero(kind == 2); tx, ty, tp, ts, ux, uy, _ = grow_trees(np.c_[xs[h], ys[h]], int(seed), outside, lumen, **hubs); trees = (h, tx, ty, tp, ts); k = len(h)
        xs, ys = np.r_[xs, tx[k:]], np.r_[ys, ty[k:]]; rad = np.r_[rad, 0.5 * ts[k:]]; kind = np.r_[kind, np.full(len(tx) - k, 2)]; way_x, way_y = np.r_[way_x, ux[k:]], np.r_[way_y, uy[k:]]; zs = np.r_[zs, depth(tx[k:], ty[k:])]
    B = lines.Banks(x=xs, y=ys, radius=rad, depth=zs, vtype=np.where(kind == 3, 0, kind), along_x=way_x, along_y=way_y)
    links = pd.DataFrame({"a": np.zeros(0, np.int64), "b": np.zeros(0, np.int64)})
    sg = sg.assign(radius=radius.astype(sg["radius"].dtype)); P = beds.Places(xy=np.c_[xs, ys], what=np.where(kind == 1, 2, np.where(kind == 2, 1, 0)).astype(np.int8), port=np.ones(len(xs), bool), node=np.r_[at.astype(np.int64), np.full(len(xs) - len(at), -1, np.int64)])
    if trees is not None:
        h, tx, ty, tp, ts = trees; k = len(h); num = np.r_[h, len(at) + np.arange(len(tx) - k)]; c = np.arange(k, len(tx)); P = dataclasses.replace(P, links=pd.DataFrame({"a": num[c], "b": num[tp[c]], "radius": 0.5 * ts[c], "kind": np.full(len(c), 2), "role": np.full(len(c), 3), "pathway": np.full(len(c), -1)}))
    R = lines.Rule(**{"lean": 0.0, "way_lumen": 0.5, "edge_level": 0.0, "left_out_most": 0.0, "rung_mm": 0.0, **rule})
    made = lines.lay(tissue.seed_key(int(seed)), 3, (-side, side, -side, side), lambda u, v: np.full(np.shape(u), length), depth, lambda u, v: np.ones(np.shape(u), bool), B, P, lumen, R, outside=outside)
    # into the network
    first = len(x); known = np.zeros(len(made.x), bool); of = np.zeros(len(made.x), np.int64); reached = np.flatnonzero(made.place_node >= 0); isold = reached < len(at); of[made.place_node[reached[isold]]] = at[reached[isold]]; known[made.place_node[reached[isold]]] = True
    fresh = ~known; of[fresh] = first + np.arange(fresh.sum()); more = pd.DataFrame({c: np.repeat(nd[c].to_numpy()[on3[:1]], fresh.sum()) for c in nd.columns}); more["x"], more["y"], more["depth"] = made.x[fresh], made.y[fresh], made.depth[fresh]
    row = sg[old].iloc[[0]]; new = pd.concat([row] * len(made.a), ignore_index=True); new["a"], new["b"], new["radius"] = of[made.a], of[made.b], made.radius; new["role"], new["kind"] = np.asarray(made.role).astype(sg["role"].dtype), np.asarray(made.kind).astype(sg["kind"].dtype)
    for c in ("a", "b"):
        new[c] = new[c].astype(sg[c].dtype)
    seg = pd.concat([sg[keep], new], ignore_index=True); nodes = pd.concat([nd, more], ignore_index=True)
    L = np.hypot(made.x[made.a] - made.x[made.b], made.y[made.a] - made.y[made.b]).sum()
    return (nodes, seg, meta, grid), {"mm per mm2": round(float(L / (4 * side**2)), 1), "banks": len(at), "arteries": int((kind != 2).sum()), "veins": int((kind == 2).sum()), **{k: v for k, v in made.counts.items() if k in ("feet", "ends_in_the_open", "left_out")}}


if __name__ == "__main__":
    out = Path(sys.argv[3]); out.mkdir(exist_ok=True)
    for name, v in json.loads(Path(sys.argv[1]).read_text()).items():
        for e in (int(q) for q in sys.argv[2].split(",")):
            net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); d.nets[e], said = relaid(net, e, **v) if v is not None else (net, {}); pic = d.picture(e, NOW, 20 + e); Image.fromarray(pic).save(out / f"{name}_{e}.png"); print(name, e, said, flush=True)
