"""fit15.py START.json STEPS.json NET_PATTERN EYES WORK ROUNDS [DAMPING] : the camera of the deep picture, by steps of Gauss and Newton, on every number of one picture (all_stats.py, medians and spreads of the 68 saved scans; every group of numbers counts the same) and on what repeats and what changes between two scans of an eye
(repeats_noise.one, the five saved pairs). Two scans an eye, no spread of the camera, the same seeds for every version. START may hold trial constants as "acquire.NAME". STEPS: {name: [step, factor?, places...]}, a place as respond.at takes it; the sign of the step is the way in which the slope is read.
WORK/rN_VERSION/pk_EYE_SCAN{,_deep}.png, WORK/rN.json (numbers after round N, distances before). env: TREE, JOBS, PAIRS (weight of the pairs, 3), LAYOUT (weight of the groups that hang on the layout, .25)."""
import json, os, subprocess, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import dataclasses, pickle, time
from multiprocessing import Pool
import numpy as np

OF_LAYOUT = ("net", "course", "gather", "stars", "agree")


def draw(job):
    from PIL import Image
    import pack_render as P
    from respond import scene_key
    from vivarium_eye_vessels.octa import randomise
    e, versions, pattern, work = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); scenes = {}
    for name, n in sorted(versions, key=lambda v: scene_key(v[1])):
        p = P.changed(P.presets.PRESETS["plex_3mm_export"], n); key = scene_key(n); os.makedirs(f"{work}/{name}", exist_ok=True)
        if key not in scenes: scenes = {key: P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))}
        for q in (0, 1):
            seed = e + 100000 * q; shot = P.acquire.acquire(dataclasses.replace(scenes[key], preset=p), seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep"))
            for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(shot.images[slab]).save(f"{work}/{name}/pk_{e}_{q}{tail}.png")
    return e


MEASURE = r'''
import glob, json, os, re, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
import all_stats, repeats_noise, repeats_table
def pairs(job):
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); g = repeats_noise.one(job)
    b = [0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]; c = g["S"] / (g["S"] + g["N"]); return np.r_[np.array(g["size"]) / np.array(g["level"]), g["rowx"][:4], g["coly"][:4], c[b], np.log(np.maximum(g["N"], 1e-3))[b]]
def single(f): return all_stats.one((f, False))
if __name__ == "__main__":
    out, folders = sys.argv[1], sys.argv[2:]; R = []
    jobs = [("saved", j) for j in repeats_table.jobs_of("saved", None)] + [(f, j) for f in folders for j in repeats_table.jobs_of(f, f)]; files = [(f, p) for f in folders for p in sorted(glob.glob(f + "/pk_*_deep.png"))]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: P = pool.map(pairs, [("deep", *j) for _, j in jobs], chunksize=1); V = pool.map(single, [p for _, p in files], chunksize=2)
    names = max((v[0] for v in V), key=len); full = lambda v: (lambda d: np.array([d.get(k, np.nan) for k in names]))(dict(zip(*v)))
    np.savez(out, names=np.array(names), folders=np.array(folders), saved=np.array([p for (f, _), p in zip(jobs, P) if f == "saved"]), pairs=np.array([[p for (f, _), p in zip(jobs, P) if f == g] for g in folders]), single=np.array([[full(v) for (f, _), v in zip(files, V) if f == g] for g in folders]))
'''


def problem(z, spread_of_pairs=0.5):
    """What the numbers want: matrices of the normalised numbers of every version (versions, numbers), and the weights."""
    from layout_answer import groups_of
    from texture import AGAIN
    real = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], [str(n) for n in real["names"]]; order = [z["names"].tolist().index(n) for n in names]; V = z["single"][:, :, order]
    ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9) & np.isfinite(V).all((0, 1)); mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); Z = (V.mean(1) - mu) / sd; w = np.zeros(len(names))
    for g, k in groups_of(names).items(): k = k & ok; w[k] = (float(os.environ.get("LAYOUT", .25)) if g.strip() in OF_LAYOUT else 1.0) / max(k.sum(), 1)
    s = z["saved"]; P = (z["pairs"].mean(1) - s.mean(0)) / np.maximum(s.std(0, ddof=1), 1e-3); wp = np.full(P.shape[1], float(os.environ.get("PAIRS", 3)) / P.shape[1]); return np.where(ok, Z, 0), w, P, wp, groups_of(names), ok


def main():
    start, steps, pattern, eyes, work, rounds = sys.argv[1:7]; damping = float(sys.argv[7]) if len(sys.argv) > 7 else 0.3; now = json.load(open(start)); steps = json.load(open(steps)); eyes = [int(e) for e in eyes.split(",")]; jobs = int(os.environ.get("JOBS", 4)); os.makedirs(work, exist_ok=True); open(work + "/measure.py", "w").write(MEASURE)
    from respond import moved
    for r in range(1, int(rounds) + 1):
        t = time.time(); V = [(f"r{r}_base", now)] + [(f"r{r}_{n}", moved(now, places, step, factor)) for n, (step, factor, *places) in steps.items()]; json.dump(dict(V), open(f"{work}/r{r}_versions.json", "w")); parts = [V[i::2] for i in (0, 1)]
        with Pool(jobs, initializer=os.setsid) as pool: pool.map(draw, [(e, part, pattern, work) for e in eyes for part in parts], chunksize=1)
        t1 = time.time(); subprocess.run(["/opt/vml/bin/python", "-B", work + "/measure.py", f"{work}/r{r}.npz", *[f"{work}/{n}" for n, _ in V]], check=True, env={**os.environ, "OMP_NUM_THREADS": "1", "JOBS": str(jobs)}); z = np.load(f"{work}/r{r}.npz", allow_pickle=True)
        Z, w, P, wp, G, ok = problem(z); f0, W = np.r_[Z[0], P[0]], np.r_[w, wp]; J = np.array([np.r_[Z[i], P[i]] - f0 for i in range(1, len(V))]).T; A = J.T @ (W[:, None] * J); b = -J.T @ (W * f0); d = np.linalg.solve(A + damping * np.eye(len(A)), b); most = np.abs(d).max(); d = d * min(1.0, 2.0 / most)
        loss = lambda f: float((W * f * f).sum()); print(f"round {r}: loss {loss(f0):.2f}, by the slopes after the step {loss(f0 + J @ d):.2f}; drawn {t1 - t:.0f} s, measured {time.time() - t1:.0f} s; pairs alone {float((wp * P[0] ** 2).sum()):.2f}", flush=True)
        for g, k in G.items(): k = k & ok; print(f"  {g:14s} {np.sqrt((Z[0][k] ** 2).mean()):.2f} -> {np.sqrt(((Z[0] + (J @ d)[:len(w)])[k] ** 2).mean()):.2f}", end="")
        print("\n  step", {n: round(float(q), 2) for n, q in zip(steps, d)}, flush=True)
        for (n, (step, factor, *places)), q in zip(steps.items(), d): now = moved(now, places, ((1 + step) ** q - 1) if factor else step * q, factor)
        json.dump(now, open(f"{work}/after_{r}.json", "w")); print("  numbers", json.dumps(now), flush=True)


if __name__ == "__main__": main()
