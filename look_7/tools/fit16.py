"""fit16.py START.json STEPS.json NET_PATTERN EYES WORK ROUNDS [DAMPING] : as fit15.py, and what readers see is in the loss (seen.py): white dots and the dark middle of one picture, the law of the brightness on the vessels and how it runs along them in two scans of an eye.
fit16.py try VERSIONS.json NET_PATTERN EYES WORK : no fit, only the table of the versions {name: camera}. The superficial picture is drawn once for an eye (it only lays the two scans on each other).
env: TREE, JOBS, PAIRS (3), SEEN (weight of the white dots and of the dark middle, 2 each), LAW (3), LAYOUT (.25)."""
import json, os, subprocess, sys
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import dataclasses, pickle, time
from multiprocessing import Pool
import numpy as np

OF_LAYOUT = ("net", "course", "gather", "stars", "agree")


def draw(job):
    from PIL import Image
    import pack_render as P
    from respond import scene_key
    from vivarium_eye_vessels.octa import randomise
    e, versions, pattern, work, upper = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); scenes = {}; asis = {k: getattr(P.acquire, k) for k in ("_SLOW_CORR", "_FLUX", "_FLUX_BELOW", "_FLUX_PX", "_GAPS_BELOW", "_SMOOTH_BELOW", "_FIELD_BELOW", "_LOSS_CALIBRE", "_CREST", "_CREST_WITHIN")}
    for name, n in sorted(versions, key=lambda v: scene_key(v[1])):
        for k, v in asis.items(): setattr(P.acquire, k, v)
        p = P.changed(P.presets.PRESETS["plex_3mm_export"], n); key = scene_key(n); os.makedirs(f"{work}/{name}", exist_ok=True)
        if key not in scenes: scenes = {key: P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))}
        for q in (0, 1):
            seed = e + 100000 * q; shot = P.acquire.acquire(dataclasses.replace(scenes[key], preset=p), seed, randomise.draw(p, seed, only=("motion",)), slabs=("superficial", "deep") if upper else ("deep",))
            for slab, tail in (("superficial", ""), ("deep", "_deep")):
                if slab in shot.images: Image.fromarray(shot.images[slab]).save(f"{work}/{name}/pk_{e}_{q}{tail}.png")
    return e


MEASURE = r'''
import glob, json, os, re, sys, warnings
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
import all_stats, repeats_noise, repeats_table, seen
def work(job):
    kind, a = job
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if kind == "pair":
            g = repeats_noise.one(("deep", *a[1])); b = [0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]; c = g["S"] / (g["S"] + g["N"]); return np.r_[np.array(g["size"]) / np.array(g["level"]), g["rowx"][:4], g["coly"][:4], c[b], np.log(np.maximum(g["N"], 1e-3))[b]]
        if kind == "law": return seen.pair(a)[1]
        if kind == "single": return all_stats.one((a, False))
        if kind == "over": return seen.over(a)[1]
        return seen.single(a)[1]
if __name__ == "__main__":
    out, upper, folders = sys.argv[1], sys.argv[2], sys.argv[3:]
    for f in folders:
        for u in glob.glob(upper + "/pk_*.png"):
            if "_deep" not in u and not os.path.exists(f + "/" + os.path.basename(u)): os.link(u, f + "/" + os.path.basename(u))
    J = []
    for f in folders:
        for j in repeats_table.jobs_of(f, f): J += [((f, "pair"), ("pair", (f, j))), ((f, "law"), ("law", (f, j)))]
        for p in sorted(glob.glob(f + "/pk_*_deep.png")): J += [((f, "single"), ("single", p)), ((f, "seen"), ("seen", p)), ((f, "over"), ("over", p))]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: V = pool.map(work, [j for _, j in J], chunksize=1)
    G = lambda f, k: [v for (where, _), v in zip(J, V) if where == (f, k)]
    names = max((v[0] for f in folders for v in G(f, "single")), key=len); full = lambda v: (lambda d: np.array([d.get(k, np.nan) for k in names]))(dict(zip(*v)))
    np.savez(out, names=np.array(names), folders=np.array(folders), pairs=np.array([G(f, "pair") for f in folders]), law=np.array([G(f, "law") for f in folders]), seen=np.array([G(f, "seen") for f in folders]), over=np.array([G(f, "over") for f in folders]), single=np.array([[full(v) for v in G(f, "single")] for f in folders]))
'''
KEPT = "/dev/shm/d/fit/pairs_saved.npy"


def of_saved():
    """The numbers of the five saved pairs, measured once (repeats_noise)."""
    if not os.path.exists(KEPT):
        code = MEASURE.split('if __name__')[0] + f"\nif __name__ == '__main__':\n    with Pool(3, initializer=os.setsid) as pool: np.save('{KEPT}', np.array(pool.map(work, [('pair', ('saved', j)) for j in repeats_table.jobs_of('saved', None)])))\n"; open("/dev/shm/d/fit/pairs_saved.py", "w").write(code); subprocess.run(["/opt/vml/bin/python", "-B", "/dev/shm/d/fit/pairs_saved.py"], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
    return np.load(KEPT)


def problem(z):
    """What the numbers want: the normalised numbers of every version, their weights, the group of each."""
    from layout_answer import groups_of
    from texture import AGAIN
    env = lambda k, v: float(os.environ.get(k, v))
    real = np.load("/dev/shm/d/fit/all_saved.npz", allow_pickle=True); keep = np.array([not any(k in str(f) for k in AGAIN) for f in real["files"]]); R, names = real["v"][keep], [str(n) for n in real["names"]]; order = [z["names"].tolist().index(n) for n in names]; V = z["single"][:, :, order]
    ok = np.isfinite(R).all(0) & (R.std(0, ddof=1) > 1e-9) & np.isfinite(V).all((0, 1)); mu, sd = R.mean(0), np.where(ok, R.std(0, ddof=1), 1); Z = np.where(ok, (V.mean(1) - mu) / sd, 0); w = np.zeros(len(names)); group = np.array([""] * len(names), dtype=object)
    for g, k in groups_of(names).items(): k = k & ok; group[k] = g.strip(); w[k] = (env("LAYOUT", .25) if g.strip() in OF_LAYOUT else 1.0) / max(k.sum(), 1)
    s = of_saved(); P = (z["pairs"].mean(1) - s.mean(0)) / np.maximum(s.std(0, ddof=1), 1e-3); part = lambda n, v, g: (v, np.full(v.shape[1], n / v.shape[1]), np.array([g] * v.shape[1], dtype=object))
    k = np.load("/dev/shm/d/fit/seen_saved.npz"); m1, s1 = np.nanmean(k["v1"], 0), np.nanstd(k["v1"], 0, ddof=1); one = np.nan_to_num((np.nanmean(z["seen"], 1) - m1) / s1); m2, s2 = k["v2"].mean(0), k["v2"].std(0, ddof=1); s2 = np.maximum(s2, np.array([.03] * 13 + [.02, .1, .05] + [.02, .01, .02] + [.03] * 4)); two = (np.nanmean(z["law"], 1) - m2) / s2
    n1 = k["names1"].tolist(); dots = np.array([not n.startswith("middle") for n in n1]); parts = [(Z, w, group), part(env("PAIRS", 3), P, "pairs"), part(env("SEEN", 2), one[:, dots], "dots"), part(env("SEEN", 2), one[:, ~dots], "middle"), part(env("LAW", 3), two, "law")]
    if "over" in z.files: m3, s3 = k["v3"].mean(0), k["v3"].std(0, ddof=1); parts.append(part(env("OVER", 1), (z["over"].mean(1) - m3) / s3, "over"))
    return np.concatenate([p[0] for p in parts], 1), np.concatenate([p[1] for p in parts]), np.concatenate([p[2] for p in parts])


def measured(work, name, versions, jobs, upper):
    subprocess.run(["/opt/vml/bin/python", "-B", work + "/measure.py", f"{work}/{name}.npz", upper, *[f"{work}/{n}" for n in versions]], check=True, env={**os.environ, "OMP_NUM_THREADS": "1", "JOBS": str(jobs)}); return np.load(f"{work}/{name}.npz", allow_pickle=True)


def table(z, names):
    F, W, G = problem(z); k = np.load("/dev/shm/d/fit/seen_saved.npz"); print(f"{'':26s}" + f"{'saved':>8s}{'spread':>8s}" + "".join(f"{n[:9]:>10s}" for n in names))
    for own, v, r in ((k["names1"].tolist(), "seen", k["v1"]), (k["names2"].tolist(), "law", k["v2"]), (k["names3"].tolist(), "over", k["v3"])):
        for i, n in enumerate(own):
            m, sd = np.nanmean(r[:, i]), np.nanstd(r[:, i], ddof=1); x = np.nanmean(z[v][:, :, i], 1); print(f"{n[:26]:26s}{m:8.3f}{sd:8.3f}" + "".join(f"{q:9.3f}{'*' if abs(q - m) > 1.5 * max(sd, .01) else ' '}" for q in x))
    s = of_saved(); P = z["pairs"].mean(1); print("share that repeats, 333 143 91 67 59 53 47 41 38 36 31 27 25 um"); [print(f"{n:12s}", " ".join(f"{q:4.2f}" for q in r[15:28])) for n, r in [("saved", s.mean(0))] + list(zip(names, P))]; print("size of the change by brightness | x lags 1-4 | y lags 1-4"); [print(f"{n:12s}", " ".join(f"{q:4.2f}" for q in r[:7]), "|", " ".join(f"{q:4.2f}" for q in r[7:11]), "|", " ".join(f"{q:4.2f}" for q in r[11:15])) for n, r in [("saved", s.mean(0))] + list(zip(names, P))]
    print("distance by group"); [print(f"{g:14s}" + " " * 28 + "".join(f"{np.sqrt((F[i][G == g] ** 2).mean()):10.2f}" for i in range(len(names)))) for g in dict.fromkeys(G) if g]; print(f"{'loss':14s}" + " " * 28 + "".join(f"{(W * F[i] ** 2).sum():10.1f}" for i in range(len(names))))


def main():
    jobs = int(os.environ.get("JOBS", 4))
    if sys.argv[1] == "try":
        versions, pattern, eyes, work = json.load(open(sys.argv[2])), sys.argv[3], [int(e) for e in sys.argv[4].split(",")], sys.argv[5]; os.makedirs(work, exist_ok=True); open(work + "/measure.py", "w").write(MEASURE); V = list(versions.items()); first = V[0][0]
        with Pool(jobs, initializer=os.setsid) as pool: pool.map(draw, [(e, [V[0]], pattern, work, True) for e in eyes], chunksize=1); pool.map(draw, [(e, V[1:], pattern, work, False) for e in eyes], chunksize=1)
        z = measured(work, "table_" + first, list(versions), jobs, f"{work}/{first}"); table(z, list(versions)); return
    start, steps, pattern, eyes, work, rounds = sys.argv[1:7]; damping = float(sys.argv[7]) if len(sys.argv) > 7 else 0.3; now = json.load(open(start)); steps = json.load(open(steps)); eyes = [int(e) for e in eyes.split(",")]; os.makedirs(work, exist_ok=True); open(work + "/measure.py", "w").write(MEASURE)
    from respond import moved
    for r in range(1, int(rounds) + 1):
        t = time.time(); V = [(f"r{r}_base", now)] + [(f"r{r}_{n}", moved(now, places, step, factor)) for n, (step, factor, *places) in steps.items()]; json.dump(dict(V), open(f"{work}/r{r}_versions.json", "w")); rest = V[1:]; parts = [rest[i::2] for i in (0, 1)]
        with Pool(jobs, initializer=os.setsid) as pool: pool.map(draw, [(e, [V[0]], pattern, work, True) for e in eyes] + [(e, part, pattern, work, False) for e in eyes for part in parts], chunksize=1)
        t1 = time.time(); z = measured(work, f"r{r}", [n for n, _ in V], jobs, f"{work}/r{r}_base"); F, W, G = problem(z); f0 = F[0]; J = (F[1:] - f0).T; A = J.T @ (W[:, None] * J); b = -J.T @ (W * f0); d = np.linalg.solve(A + damping * np.eye(len(A)), b); most = np.abs(d).max(); d = d * min(1.0, 2.0 / most)
        loss = lambda f: float((W * f * f).sum()); print(f"round {r}: loss {loss(f0):.2f}, by the slopes after the step {loss(f0 + J @ d):.2f}; drawn {t1 - t:.0f} s, measured {time.time() - t1:.0f} s", flush=True)
        print("  " + "  ".join(f"{g} {np.sqrt((f0[G == g] ** 2).mean()):.2f} -> {np.sqrt(((f0 + J @ d)[G == g] ** 2).mean()):.2f}" for g in dict.fromkeys(G) if g)); print("  step", {n: round(float(q), 2) for n, q in zip(steps, d)}, flush=True)
        for (n, (step, factor, *places)), q in zip(steps.items(), d): now = moved(now, places, ((1 + step) ** q - 1) if factor else step * q, factor)
        json.dump(now, open(f"{work}/after_{r}.json", "w")); print("  numbers", json.dumps(now), flush=True)


if __name__ == "__main__": main()
