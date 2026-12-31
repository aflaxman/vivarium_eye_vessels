"""net_mosaic.py OUT EYES UM SEED PATTERN [PATTERN ...] : finished networks (pickles) whose deep bed (bed 3) comes region by region, in regions of about UM um, from the networks of the PATTERNs (the same eye, * stands for its number; the first gives all other beds). A piece belongs to the network whose own smooth random number is the greatest at its middle (as patchwork.py does with pictures).
Ends that a border cuts stay open. -> OUT/pk_EYE.pkl. env SHARES=a,b,... : added to the numbers of the networks (0: all alike), so that one comes oftener."""
import os, pickle, sys
import numpy as np
import pandas as pd
from multiprocessing import Pool
from scipy import ndimage as nd


def regions(rng, n, um, step=0.01, half=2.6):
    size = int(2 * half / step); g = np.array([nd.gaussian_filter(rng.standard_normal((size, size)), um / 2355 / step, mode="wrap") for _ in range(n)]); return (g - g.mean((1, 2), keepdims=True)) / g.std((1, 2), keepdims=True)


def put_together(nets, rng, um, plus=None, step=0.01, half=2.6):
    g = regions(rng, len(nets), um, step, half); g += 0 if plus is None else np.array(plus)[:, None, None]; which = g.argmax(0); parts, nodes, first = [], [], 0
    for k, (n, s, _, _) in enumerate(nets):
        x, y = n["x"].to_numpy(float), n["y"].to_numpy(float); a, b = s["a"].to_numpy(), s["b"].to_numpy(); at = lambda v: np.clip(((v + half) / step).astype(int), 0, which.shape[0] - 1); mine = which[at((y[a] + y[b]) / 2), at((x[a] + x[b]) / 2)] == k; deep = s["bed"].to_numpy() == 3
        t = s[(deep & mine) | (~deep & (k == 0))].copy(); used = np.zeros(len(n), bool); used[t["a"].to_numpy()] = used[t["b"].to_numpy()] = True
        if k == 0: used[:] = True
        new = np.cumsum(used) - 1 + first; t["a"], t["b"] = new[t["a"].to_numpy()].astype(a.dtype), new[t["b"].to_numpy()].astype(b.dtype); st = t["strand"].to_numpy().copy(); st[st >= 0] += k * 10_000_000 if st.dtype.itemsize >= 8 else 0; t["strand"] = st; parts.append(t); nodes.append(n[used]); first += int(used.sum())
    return pd.concat(nodes, ignore_index=True), pd.concat(parts, ignore_index=True), nets[0][2], nets[0][3]


def one(job):
    e, out, um, seed, patterns, plus = job; nets = [pickle.load(open(p.replace("*", str(e)), "rb")) for p in patterns]; net = put_together(nets, np.random.default_rng([seed, e]), um, plus); pickle.dump(net, open(f"{out}/pk_{e}.pkl", "wb")); d = lambda s: int((s["bed"].to_numpy() == 3).sum()); print(e, "deep pieces", d(net[1]), "of", [d(n[1]) for n in nets], flush=True)


if __name__ == "__main__":
    out, eyes, um, seed = sys.argv[1], [int(e) for e in sys.argv[2].split(",")], float(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True); plus = [float(v) for v in os.environ["SHARES"].split(",")] if os.environ.get("SHARES") else None
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(one, [(e, out, um, seed, sys.argv[5:], plus) for e in eyes], chunksize=1)
