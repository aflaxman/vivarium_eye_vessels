"""fit_greys.py CAMERA.json OUT.json EYES NETS : the numbers of the display and of the ground (black, white, the gains of the two slabs, offset and scale of the two noise zones), so that the histograms of the greys of both layers lie where those of the saved scans lie, in the field and in the dark middle. Gauss-Newton on 8 eyes, one scan each.
env GAMMA (1.0), ROUNDS (3), RIDGE (.3), FREE=names (all), HOLD=names. A number of a scan is a density of greys in a step of greys, per mille a grey, in spreads of the saved scans."""
import glob, json, os, sys, time
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import lsq_linear
from shape import ridges, middle_of, UP, UM
from stand import Stand
AG = ("good062", "good074", "good077", "good053", "good068"); EDGE = np.array([0, 1, 2, 4, 7, 11, 16, 24, 34, 48, 64, 84, 108, 136, 168, 204, 256]); PLACES = (("deep", "field", 1.0), ("deep", "middle", 0.7), ("superficial", "field", 0.7), ("superficial", "middle", 0.5))
STEP = {"display.black": (0.004, False), "display.white": (0.03, False), "slabs.superficial.gain": (0.06, True), "slabs.deep.gain": (0.06, True), "noise.0.offset": (0.004, False), "noise.0.scale": (0.1, True), "noise.1.offset": (0.004, False), "noise.1.scale": (0.1, True), "acquire._SHOULDER": (0.2, False)}
FILL = {"display.black": 0.0731, "display.white": 0.676, "slabs.superficial.gain": 1.0, "noise.0.offset": 0.11, "noise.0.scale": 0.018, "acquire._SHOULDER": 0.0}


def outline(a): k, t = ridges(nd.gaussian_filter(nd.zoom(a.astype(float), UP, order=3, mode="nearest"), 0.6)); m = middle_of(k); return (nd.distance_transform_edt(~m) - nd.distance_transform_edt(m))[::UP, ::UP] * UM
def dens(a, q):
    out = {}
    for w, z in (("field", q > 100), ("middle", q < -60)): h = np.bincount(a[z], minlength=256) / max(z.sum(), 1); out[w] = np.array([1000 * h[x:y].sum() / (y - x) for x, y in zip(EDGE[:-1], EDGE[1:])]) if z.sum() > 300 else np.full(len(EDGE) - 1, np.nan)
    return out
def saved():
    f = "/dev/shm/d/fit/greys_saved.npz"
    if not os.path.exists(f):
        got = {}
        for slab in ("deep", "superficial"):
            rows = [dens(a, outline(a)) for g in sorted(glob.glob(S + f"/real/aroma_open/good*_{slab}.png")) if not any(k in g for k in AG) for a in [np.asarray(Image.open(g).convert("L"))]]
            for w in ("field", "middle"): got[f"{slab} {w}"] = np.array([r[w] for r in rows])
        np.savez(f, **got)
    return dict(np.load(f))
R = saved(); MU = {k: np.nanmean(v, 0) for k, v in R.items()}; SD = {k: np.nanstd(v, 0, ddof=1) for k, v in R.items()}; SLABS = tuple(os.environ.get("SLABS", "superficial,deep").split(",")); PLACES = tuple(p for p in PLACES if p[0] in SLABS); USE = {k: MU[k] > (0.15 if "field" in k else 0.6) for k in R}


def numbers(pics, eyes, Q):
    rows = []
    for e in eyes: d = {s: dens(pics[e, s], Q[e, s]) for s in SLABS}; rows.append(np.concatenate([(w ** 0.5) * ((d[s][p] - MU[f"{s} {p}"]) / SD[f"{s} {p}"])[USE[f"{s} {p}"]] for s, p, w in PLACES]))
    return np.array(rows)
def show(tag, y):
    i = 0; print(tag, f"root mean square {np.sqrt(np.nanmean(y ** 2)):.2f}")
    for s, p, w in PLACES: n = USE[f"{s} {p}"].sum(); print(f"  {s[:4]} {p:6s}" + "".join(f"{v / w ** 0.5:+6.1f}" for v in y[i:i + n])); i += n


if __name__ == "__main__":
    base = json.load(open(sys.argv[1])); eyes = list(map(int, sys.argv[3].split(","))); t0 = time.time(); stand = Stand(eyes, sys.argv[4]); base = {**FILL, **base, "display.gamma": float(os.environ.get("GAMMA", 1.0))}
    free = [n for n in STEP if (not os.environ.get("FREE") or n in os.environ["FREE"].split(",")) and n not in os.environ.get("HOLD", "").split(",")]
    first = stand.draw({"base": base}, SLABS)["base"]; Q = {k: outline(a) for k, a in first.items()}; y = np.nanmean(numbers(first, eyes, Q), 0); print("steps of greys", " ".join(f"{a}-{b - 1}" for a, b in zip(EDGE[:-1], EDGE[1:]))); show("start", y); print(f"{time.time() - t0:.0f} s", flush=True)
    def moved(c, x): return {**c, **{n: (c[n] * (1 + STEP[n][0]) ** v if STEP[n][1] else c[n] + STEP[n][0] * v) for n, v in zip(free, x)}}
    for r in range(int(os.environ.get("ROUNDS", 3))):
        got = stand.draw({n: moved(base, np.eye(len(free))[i]) for i, n in enumerate(free)}, SLABS); J = np.array([np.nanmean(numbers(got[n], eyes, Q), 0) - y for n in free]).T; lam = float(os.environ.get("RIDGE", 0.3)); least = np.array([-min(4.0, base[n] / STEP[n][0] + 1e-9) if n == "acquire._SHOULDER" else -4.0 for n in free]); x = lsq_linear(np.vstack([J, lam * np.eye(len(free))]), np.r_[-y, np.zeros(len(free))], bounds=(least, 4)).x
        best = None; trial = stand.draw({str(k): moved(base, k * x) for k in (0.6, 1.0)}, SLABS)
        for k, g in trial.items(): z = np.nanmean(numbers(g, eyes, Q), 0); best = (np.nanmean(z ** 2), k, z, g) if best is None or np.nanmean(z ** 2) < best[0] else best
        if best[0] >= np.nanmean(y ** 2): print("no better"); break
        base = moved(base, float(best[1]) * x); y = best[2]; show(f"round {r + 1} ({best[1]})", y); print("  ", {n: round(base[n], 4) for n in free}, f"{time.time() - t0:.0f} s", flush=True)
        json.dump(base, open(sys.argv[2], "w"))
    json.dump(base, open(sys.argv[2], "w")); stand.close()
