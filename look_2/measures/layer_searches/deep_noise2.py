"""The noise of the outer zone, now that the inner one ends at the border of the layers, on saved networks: random cameras, a linear answer with squares, the best.
python deep_noise2.py RUNS OUT.json NET.pkl NET.pkl ..."""
import pickle
from whole_camera import *
from PIL import Image
from deep_search import numbers
from deep_fit import targets
from numbers14 import as_print
from scipy.optimize import minimize
BASE = json.loads(Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/instrument_3/trial/settings.json").read_text())
V = {"noise.1.offset": (0.02, 0.015, -0.03, 0.07), "noise.1.scale": (0.0085, 0.0025, 0.002, 0.03), "noise.1.scale_per_um": (0.09, 0.03, 0.0, 0.25), "noise.1.corr_fast_px": (0.80, 0.07, 0.4, 1.1), "noise.1.corr_slow_px": (0.64, 0.07, 0.3, 1.0), "slabs.deep.gain": (1.0, 0.08, 0.7, 1.3), "slabs.deep.top": (16.5, 2.5, 8.0, 26.0), "removal_residue": (0.08, 0.05, 0.0, 0.4)}
GROUPS = ("grain", "grain along", "grain across", "tones", "vessel", "grey", "radius", "spectrum", "rim grey", "ranks", "patches", "cells")
if __name__ == "__main__":
    runs, out, nets = int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]; m, sd, groups = targets(); groups = [g for g in GROUPS if g in groups]; names = list(V); keep = out.with_suffix(".runs.json"); old = json.loads(keep.read_text()) if keep.exists() else []; made = {p: pickle.load(open(p, "rb")) for p in nets}
    for k in range(len(old), runs):
        z = np.clip(np.random.default_rng([19, k]).normal(size=len(names)), -1.7, 1.7) if k >= len(nets) else np.zeros(len(names)); p = nets[k % len(nets)]; x = {n: float(np.clip(V[n][0] + V[n][1] * c, *V[n][2:])) for n, c in zip(names, z)}; s = {**BASE, **x, "slabs.deep.top": ("ZEISS_IPL", -x["slabs.deep.top"])}
        pic = as_print(pictures(made[p], camera_of(s), 900 + k, ("deep",))["deep"]); q = Path(f"/dev/shm/look2/noise2_{k % len(nets)}.png"); Image.fromarray(pic).save(q); v = numbers(pic, q); old.append([z.tolist(), k % len(nets), {g: [float(a) for a in v[g]] for g in groups}]); keep.write_text(json.dumps(old))
    X = np.array([o[0] for o in old]); E = np.array([[o[1] == i for i in range(len(nets))] for o in old], float); Y = np.concatenate([np.clip((np.array([o[2][g] for o in old]) - m[g]) / sd[g], -12, 12) for g in groups], 1); at, i = {}, 0
    for g in groups:
        at[g] = slice(i, i + len(m[g])); i += len(m[g])
    A = np.concatenate([E, X, X**2 - 1], 1); pen = np.diag([1e-6] * len(nets) + [2.0] * len(names) + [12.0] * len(names)); K = np.linalg.inv(A.T @ A + pen); B = K @ A.T @ Y; left = Y - A @ B; own = (left**2).mean(0) * len(old) / max(len(old) - np.trace(A @ K @ A.T), 5.0)
    row = lambda x: np.concatenate([np.full(len(nets), 1 / len(nets)), x, x**2 - 1])
    def cost(x):
        a = row(x); z = a @ B; var = float(a @ K @ a) * own; return sum(np.sqrt(np.mean(z[at[g]] ** 2 + var[at[g]])) for g in groups)
    lim = [(max(-1.7, (V[n][2] - V[n][0]) / V[n][1]), min(1.7, (V[n][3] - V[n][0]) / V[n][1])) for n in names]; x = min((minimize(cost, s, method="L-BFGS-B", bounds=lim) for s in (np.zeros(len(names)), 0.5 * np.ones(len(names)), -0.5 * np.ones(len(names)))), key=lambda r: r.fun).x
    r = lambda z, g: float(np.sqrt(np.mean(z[at[g]] ** 2))); a0, a1 = row(np.zeros(len(names))) @ B, row(x) @ B; print(f"{'':14s} centre  best"); [print(f"{g:14s} {r(a0, g):6.2f} {r(a1, g):6.2f}") for g in groups]; print(f"{'mean':14s} {np.mean([r(a0, g) for g in groups]):6.2f} {np.mean([r(a1, g) for g in groups]):6.2f}")
    best = {n: round(float(np.clip(V[n][0] + V[n][1] * c, *V[n][2:])), 5) for n, c in zip(names, x)}; print(best); out.write_text(json.dumps(best))
