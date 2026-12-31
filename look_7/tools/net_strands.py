"""net_strands.py IN_PATTERN OUT EYES WAVE_UM STUB_UM LUMEN_UM POWER HELD_LO HELD_HI [ROUNDS=400] : finished networks whose deep bed is laid in strands. The capillaries of the deep bed run through their junctions as vessels (net_vessels.py), smoothed along themselves over WAVE_UM (0: not); a side stub shorter than STUB_UM by
which a capillary from the bed above lands on a strand is no part of the deep bed any more, it comes down obliquely (its depth runs evenly from the end above to the strand, bed 4 as other capillaries between beds); every vessel has one lumen all along, LUMEN_UM (its mean over the vessel / LUMEN_UM) ^ POWER, held within HELD_LO..HELD_HI um; pieces of the crowns stay."""
import os, pickle, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from net_smooth import smoothed
from net_vessels import vessels


def one(job):
    e, pattern, out, wave, stub, lumen, power, lo, hi, rounds = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); nd, sg = nd.copy(), sg.copy()
    A, B = sg["a"].to_numpy(), sg["b"].to_numpy(); bed, role = sg["bed"].to_numpy().copy(), sg["role"].to_numpy().copy(); x, y, z = (nd[c].to_numpy(float).copy() for c in ("x", "y", "depth")); n = len(x)
    pick = np.flatnonzero((bed == 3) & (role == 7) & (A != B)); d3 = np.bincount(np.r_[A[bed == 3], B[bed == 3]], minlength=n); d = np.bincount(np.r_[A, B], minlength=n); L = np.hypot(x[A] - x[B], y[A] - y[B])
    at = {}
    for i in pick.tolist(): at.setdefault(A[i], []).append(i); at.setdefault(B[i], []).append(i)
    between = {}
    for i in np.flatnonzero((bed != 3)).tolist():
        for q in (A[i], B[i]):
            if d3[q] == 1: between.setdefault(q, []).append(i)
    gone = 0
    for q in np.flatnonzero((d3 == 1) & (d >= 2)).tolist():  # an end of the deep bed that hangs on another bed
        if q not in at or q not in between: continue
        way, here, long = [], q, 0.0; i = at[q][0]
        while True:
            way.append(i); long += L[i]; here = B[i] if A[i] == here else A[i]
            if d3[here] != 2 or long > stub / 1000: break
            nxt = [k for k in at.get(here, []) if k != i]
            if len(nxt) != 1: break
            i = nxt[0]
        if long > stub / 1000 or d3[here] < 3: continue
        up = between[q][0]; top = B[up] if A[up] == q else A[up]; whole = long + np.hypot(x[top] - x[q], y[top] - y[q]) + 1e-9; run, last = 0.0, here
        for i in way[::-1]:
            run += L[i]; last = B[i] if A[i] == last else A[i]; z[last] = z[here] + (z[top] - z[here]) * run / whole
        bed[way] = bed[up]; role[way] = role[up]; gone += 1
    nd["depth"] = z.astype(nd["depth"].dtype); sg["bed"], sg["role"] = bed.astype(sg["bed"].dtype), role.astype(sg["role"].dtype); said = {}
    if wave > 0: nd, sg, said = smoothed(nd, sg, wave / 1000, rounds)
    x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); pick = np.flatnonzero((bed == 3) & (role == 7) & (A != B)); a, b = A[pick], B[pick]; of, long, ends = vessels(x, y, a, b); w = np.hypot(x[a] - x[b], y[a] - y[b]); r = sg["radius"].to_numpy(float).copy()
    mean = np.bincount(of, weights=w * r[pick]) / np.maximum(np.bincount(of, weights=w), 1e-12); sd = float(os.environ.get("LUMEN_SD", 0))
    if sd > 0:  # the lumens of the vessels: normal in their logarithm, spread SD, in the order that is LUMEN_OWN of its own (the network's means) and otherwise by chance
        from scipy.special import ndtri
        own = float(os.environ.get("LUMEN_OWN", .6)); m = len(mean); z = ndtri((np.argsort(np.argsort(mean)) + .5) / m); z = own * z + np.sqrt(1 - own * own) * np.random.default_rng([e, 77]).standard_normal(m); size = 0.0005 * lumen * np.exp(sd * z)
    else: size = 0.0005 * lumen * (mean / (0.0005 * lumen)) ** power
    r[pick] = np.clip(size, 0.0005 * lo, 0.0005 * hi)[of]
    s = sg["strand"].to_numpy().copy(); s[pick] = s.max() + 1 + of; sg["strand"], sg["radius"] = s, r.astype(sg["radius"].dtype); pickle.dump((nd, sg, meta, grid), open(f"{out}/pk_{e}.pkl.tmp", "wb")); os.replace(f"{out}/pk_{e}.pkl.tmp", f"{out}/pk_{e}.pkl")
    print(e, "stubs", gone, {k: round(v, 1) for k, v in said.items()}, "vessels", len(long), "median um", round(1000 * float(np.median(long))), "by length", round(1000 * float((long ** 2).sum() / long.sum())), "lumen um", np.round(2000 * np.percentile(r[pick], [5, 50, 95]), 1).tolist(), flush=True)


if __name__ == "__main__":
    pattern, out, eyes = sys.argv[1:4]; num = list(map(float, sys.argv[4:10])); rounds = int(sys.argv[10]) if len(sys.argv) > 10 else 400; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(one, [(int(e), pattern, out, *num, rounds) for e in eyes.split(",")], chunksize=1)
