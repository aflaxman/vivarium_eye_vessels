"""fit18.py = fit17.py with a third part of the loss (more_rows.py: how the lines change outwards from the dark middle, how strong and wide they are) and `solve`: fit18.py solve START.json STEPS.json WORK ROUND OUT.json [DAMPING] = the step of a round whose pictures are there, without drawing.
fit18.py START.json STEPS.json NETS EYES WORK ROUNDS [DAMPING] : the whole camera fitted to both layers at once (Gauss-Newton on the numbers of flick.py: pairs of scans, single scans, the 900 statistics of the deep layer), drawn by the stand of cameras, two scans an eye. STEPS: {name: [step, factor?, places ...]}.
fit18.py show START.json VERSIONS.json NETS EYES WORK : no fit: the versions {name: {place: value}} over the start, their distance from the saved scans by group. fit18.py table NPZ ... : the same of files that flick.py wrote.
env JOBS, TREE, WEIGHTS (json: group -> weight)."""
import json, os, subprocess, sys, time
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
SAVED, DARK, MORE = "/dev/shm/d/fit/flick_saved.npz", "/dev/shm/d/fit/dark_saved.npz", "/dev/shm/d/fit/more_saved.npz"
WEIGHT = {"de rimward": 3, "su rimward": 1, "de thick": 3, "su thick": 1, "de ring": 3, "de bands": 3, "de ground": 1.5, "su ring": 1, "de lines": 3, "su lines": 2, "de strength": 2, "su strength": 2, "de level": 1.5, "su level": 1.5, "de specks": 2, "su specks": 1, "de follow": 1, "su follow": 1, "de spectra": 1.5, "su spectra": 1.5, "de greys": 3, "su greys": 3, "all": .7, "layout": .2}
OF_LAYOUT = ("net", "course", "gather", "stars", "agree")
HELD = {"smooth_across": (.5, 1.5), "removal_even.0": (0.0, .9), "gaps.left": (0.0, 1.0), "uneven.capillaries.0": (.05, 1.0), "uneven.venules.0": (.05, 1.0), "removal_background.0": (0.0, .98), "display.local_background.0": (0.0, .98), "removal_wide.0": (0.0, .9), "sharpness.share": (0.0, .6), "speckle_corr": (.05, .95), "smooth_px": (.2, 1.5)}


def held(numbers):
    """The numbers inside what the package takes (shares)."""
    from respond import at
    n = json.loads(json.dumps(numbers))
    for p, (lo, hi) in HELD.items():
        try: h, k = at(n, p)
        except (KeyError, TypeError): continue
        if isinstance(h[k], (int, float)): h[k] = float(min(max(h[k], lo), hi))
    return n


def group_of(n):
    """The group of a number, whether its logarithm counts, and the least spread that it is measured by."""
    w = n.split(); t = w[0]
    if t == "all": return "all", False, 1e-9
    if w[1] in ("rimward", "thick"): return (f"{t} {w[1]}", False, -.04) if n not in ("su thick mm/mm2_w4.0", "de thick mm/mm2_w4.0", "de thick wide_and_strong_mm/mm2") else (None, False, 1)
    if w[1] in ("ring", "bands", "ground"): return (f"{t} {w[1]}", False, 1.5 if w[2] in ("q50", "q75", "q90", "mean") else .04) if f"{t} {w[1]}" in WEIGHT else (None, False, 1)
    if w[1] == "lines": return (f"{t} lines", w[3] in ("var", "one"), {"var": .15, "one": .1}.get(w[3], .025)) if w[2] != "slanted" and w[3] in ("var", "a1", "a2", "a3", "c1", "c2", "one", "skew", "q5", "q95") else (None, False, 1)
    if w[1] == "strength": return (f"{t} strength", w[2] == "var", {"var": .15, "skew": .12, "mean": .02}.get(w[2], .025)) if w[2] in ("var", "a1", "a2", "c1", "skew", "mean") else (None, False, 1)
    if w[1] == "level": return (f"{t} level", w[2] == "var", {"var": .12, "skew": .15}.get(w[2], .015)) if w[2] in ("var", "x1", "y1", "skew") else (None, False, 1)
    if w[1] == "specks": return f"{t} specks", False, .05
    if w[1] == "islands": return (f"{t} specks", False, 1e-3) if "1-3 px a" in n or "4-9 px a" in n or "10-30 px a" in n else (None, False, 1)
    if w[1] == "follow": return (f"{t} follow", False, 1e-3) if "stopped" not in n else (None, False, 1)
    if w[1] in ("power", "signal", "noise"): return (f"{t} spectra", False, .08) if w[2] != "slanted" else (None, False, 1)
    if w[1] == "greys": return (f"{t} greys", False, .004) if w[2] not in ("1", "black", "white") else (None, False, 1)
    return None, False, 1


def problem(names, V):
    from layout_answer import groups_of
    z, zd, zm = (np.load(q, allow_pickle=True) for q in (SAVED, DARK, MORE)); z = {"names": list(z["names"]) + [n for q in (zd, zm) for n, c in zip(q["names"], q["count"]) if c >= 40], "mean": np.r_[(z["mean"], *(q["mean"][q["count"] >= 40] for q in (zd, zm)))], "spread": np.r_[(z["spread"], *(q["spread"][q["count"] >= 40] for q in (zd, zm)))]}; at = {str(n): i for i, n in enumerate(z["names"])}; names = [str(n) for n in names]; F, W, G = [], [], []
    fine = {}
    for g, k in groups_of([n[4:] if n.startswith("all ") else "-" for n in names]).items():
        for i in np.flatnonzero(k): fine[i] = g.strip()
    weights = {**WEIGHT, **json.loads(os.environ.get("WEIGHTS", "{}"))}
    for i, n in enumerate(names):
        g, log, least = group_of(n); j = at.get(n)
        if g is None or j is None: continue
        m, s, v = z["mean"][j], z["spread"][j], V[:, i]
        if g == "all":
            if i not in fine or not s > 1e-9: continue
            g = "all " + fine[i]
        if log: s, m, v = max(s / max(m, 1e-9), least), np.log(max(m, 1e-9)), np.log(np.maximum(v, 1e-9))
        else: s = max(s, least if least > 0 else -least * abs(m))
        f = (v - m) / s
        if not np.isfinite(f).all(): continue
        F.append(np.clip(f, -8, 8)); G.append(g)
    G = np.array(G, dtype=object); F = np.array(F).T; W = np.zeros(len(G))
    for g in dict.fromkeys(G): k = G == g; w = weights["layout" if g[4:] in OF_LAYOUT else "all"] if g.startswith("all ") else weights[g]; W[k] = w / k.sum()
    return F, W, G


def table(versions, F, W, G):
    print(f"{'distance by group':18s}" + "".join(f"{v[:11]:>12s}" for v in versions))
    for g in dict.fromkeys(G): print(f"{g:18s}" + "".join(f"{np.sqrt((f[G == g] ** 2).mean()):12.2f}" for f in F))
    print(f"{'loss':18s}" + "".join(f"{(W * f * f).sum():12.1f}" for f in F), flush=True)


def draw(stand, versions, work):
    from PIL import Image
    todo = {n: c for n, c in versions.items() if not os.path.exists(f"{work}/{n}/done")}; names = list(todo)
    for i in range(0, len(names), 5):
        for q in (0, 1):
            for n, pics in stand.draw({k: todo[k] for k in names[i:i + 5]}, ("superficial", "deep"), q).items():
                os.makedirs(f"{work}/{n}", exist_ok=True); json.dump(todo[n], open(f"{work}/{n}.json", "w"))
                for (e, b), a in pics.items(): Image.fromarray(a).save(f"{work}/{n}/pk_{e}_{q}{'_deep' if b == 'deep' else ''}.png")
        for n in names[i:i + 5]: open(f"{work}/{n}/done", "w").close()


def measure(work, name, versions):
    out = f"{work}/{name}.npz"
    if os.path.exists(out): os.remove(out)
    subprocess.run(["/opt/vml/bin/python", "-W", "ignore", "-B", S + "/tools_real/flick.py", out, *[f"{n}=@{work}/{n}" for n in versions]], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"}); z = np.load(out, allow_pickle=True); order = [z["versions"].tolist().index(n) for n in versions]
    dark = f"{work}/{name}.dark.npz"; subprocess.run(["/opt/vml/bin/python", "-W", "ignore", "-B", S + "/tools_real/dark_bands.py", dark, *[f"{n}=@{work}/{n}" for n in versions]], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"}); d = np.load(dark, allow_pickle=True); assert d["versions"].tolist() == list(versions)
    more = f"{work}/{name}.more.npz"; subprocess.run(["/opt/vml/bin/python", "-W", "ignore", "-B", S + "/tools_real/more_rows.py", more, *[f"{n}=@{work}/{n}" for n in versions]], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"}); m = np.load(more, allow_pickle=True); assert m["versions"].tolist() == list(versions)
    return [str(n) for q in (z, d, m) for n in q["names"]], np.hstack([z["v"][order], d["v"], m["v"]])


def joined(f):
    """The rows of flick.py, dark_bands.py and more_rows.py of one set of versions."""
    z = np.load(f, allow_pickle=True); n, v = list(z["names"]), z["v"]
    for tail in (".dark.npz", ".more.npz"):
        g = f[:-4] + tail
        if os.path.exists(g): d = np.load(g, allow_pickle=True); n, v = n + list(d["names"]), np.hstack([v, d["v"][[d["versions"].tolist().index(q) for q in z["versions"]]]])
    return [str(q) for q in z["versions"]], n, v


def step_of(names, F, W, G, damping, tell=""):
    """The step of least squares by the slopes, and what it says."""
    f0 = F[0]; J = (F[1:] - f0).T; A = J.T @ (W[:, None] * J); b = -J.T @ (W * f0); d = np.linalg.solve(A + damping * np.eye(len(A)), b); most = np.abs(d).max(); d = d * min(1.0, 2.0 / most); loss = lambda f: float((W * f * f).sum())
    print(f"{tell}loss {loss(f0):.2f}, by the slopes after the step {loss(f0 + J @ d):.2f}"); print("  " + "  ".join(f"{g} {np.sqrt((f0[G == g] ** 2).mean()):.2f} -> {np.sqrt(((f0 + J @ d)[G == g] ** 2).mean()):.2f}" for g in dict.fromkeys(G))); print("  step", {n: round(float(q), 2) for n, q in zip(names, d)}); print("  one number less: loss", {n: round(loss(f0 + J @ _without(A, b, damping, i)), 2) for i, n in enumerate(names)}, flush=True); return d, J


def main():
    if sys.argv[1] == "solve":
        from respond import moved
        start, steps, work, r, out = sys.argv[2:7]; damping = float(sys.argv[7]) if len(sys.argv) > 7 else .3; now = json.load(open(start)); steps = json.load(open(steps)); f = f"{work}/r{r}.npz"; g = f"{work}/r{r}.more.npz"
        if not os.path.exists(g): vs = [str(q) for q in np.load(f, allow_pickle=True)["versions"]]; subprocess.run(["/opt/vml/bin/python", "-W", "ignore", "-B", S + "/tools_real/more_rows.py", g, *[f"{n}=@{work}/{n}" for n in vs]], check=True, env={**os.environ, "OMP_NUM_THREADS": "1"})
        vs, n, v = joined(f); order = [vs.index(f"r{r}_base")] + [vs.index(f"r{r}_{k}") for k in steps]; F, W, G = problem(n, v[order]); d, J = step_of(list(steps), F, W, G, damping, f"round {r}: ")
        for (k, (step, factor, *places)), q in zip(steps.items(), d): now = moved(now, places, ((1 + step) ** q - 1) if factor else step * q, factor)
        now = held(now); json.dump(now, open(out, "w")); print("  numbers", json.dumps(now)); return
    if sys.argv[1] == "table":
        for f in sys.argv[2:]:
            vs, n, v = joined(f); print(f); table(vs, *problem(n, v))
        return
    from respond import moved
    from stand import Stand
    if sys.argv[1] == "show":
        base, V, nets, eyes, work = json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), sys.argv[4], [int(e) for e in sys.argv[5].split(",")], sys.argv[6]; os.makedirs(work, exist_ok=True); full = {}
        for n, ch in V.items():
            c = json.loads(json.dumps(base)); ch = dict(ch); f = ch.pop("x gain", 1.0)
            for k, v in ch.items():
                if k in c or k.startswith("acquire.") or "." not in k: c[k] = v
                else:
                    from respond import at
                    try: h, i = at(c, k); h[i] = v
                    except KeyError: c[k] = v
            c["slabs.deep.gain"] *= f; full[n] = c
        stand = Stand(eyes, nets); draw(stand, full, work); stand.close(); names, v = measure(work, "table_" + list(V)[0], list(full)); table(list(full), *problem(names, v)); return
    start, steps, nets, eyes, work, rounds = sys.argv[1:7]; damping = float(sys.argv[7]) if len(sys.argv) > 7 else .3; now = json.load(open(start)); steps = json.load(open(steps)); eyes = [int(e) for e in eyes.split(",")]; os.makedirs(work, exist_ok=True); stand = Stand(eyes, nets)
    for r in range(1, int(rounds) + 1):
        t = time.time(); V = {f"r{r}_base": now, **{f"r{r}_{n}": held(moved(now, places, step, factor)) for n, (step, factor, *places) in steps.items()}}; draw(stand, V, work); t1 = time.time(); names, v = measure(work, f"r{r}", list(V)); F, W, G = problem(names, v); print(f"round {r}: drawn {t1 - t:.0f} s, measured {time.time() - t1:.0f} s"); d, J = step_of(list(steps), F, W, G, damping)
        np.savez(f"{work}/slopes_{r}.npz", J=J, f0=F[0], W=W, G=G, steps=np.array(list(steps)), d=d)
        for (n, (step, factor, *places)), q in zip(steps.items(), d): now = moved(now, places, ((1 + step) ** q - 1) if factor else step * q, factor)
        now = held(now); json.dump(now, open(f"{work}/after_{r}.json", "w")); print("  numbers", json.dumps(now), flush=True)
    V = {f"r{int(rounds) + 1}_base": now}; draw(stand, V, work); stand.close(); names, v = measure(work, f"r{int(rounds) + 1}", list(V)); table(["last"], *problem(names, v))


def _without(A, b, damping, i):
    k = np.arange(len(A)) != i; d = np.zeros(len(A)); d[k] = np.linalg.solve(A[np.ix_(k, k)] + damping * np.eye(k.sum()), b[k]); return d


if __name__ == "__main__": main()
