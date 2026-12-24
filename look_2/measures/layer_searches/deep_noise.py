"""The noise of the deep zone and the top of the deep slab set on the published deep pictures: random settings of the camera on three networks, a linear answer, the best.  python deep_noise.py RUNS"""
import dataclasses, json, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_b", str(Path(__file__).resolve().parent)]
import numpy as np
from PIL import Image
from vivarium_eye_vessels.octa import presets, scene, surfaces, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import interchange
from deep_numbers import as_print, deep_numbers
C = Path(__file__).resolve().parent.parent / "controls_deep"; EYES = (111, 119, 127)
V = {"offset": (0.055, 0.012, 0.02, 0.1), "scale": (0.036, 0.005, 0.015, 0.06), "corr_fast_px": (0.78, 0.08, 0.4, 1.1), "corr_slow_px": (0.60, 0.08, 0.3, 1.0), "top": (15.0, 3.0, 5.0, 25.0), "gain": (1.0, 0.08, 0.7, 1.3), "residue": (0.26, 0.10, 0.0, 0.7)}
GROUPS = {"grain": [.004, .004, .05, .012, .02], "grain along": [.04, .04, .05, .05], "grain across": [.04, .04, .05, .05], "tones": [.01, .01, .02, .025, .03, .03], "vessel": [.02] * 7, "grey": [.02] * 7, "radius": [35.0], "spectrum": [.8, .4, .4, .4, .4, .3, .3, .5]}
names = list(V); q = presets.preset("plex_3mm_matched"); nets = {e: interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6") for e in EYES}


def cam(x):
    slabs = dict(q.slabs); slabs["deep"] = dataclasses.replace(slabs["deep"], top=("IPL_INL", -x["border"]) if "border" in x else ("ZEISS_IPL", -x["top"]), gain=x["gain"])
    n1 = dataclasses.replace(q.noise[1], offset=x["offset"], scale=x["scale"], corr_fast_px=x["corr_fast_px"], corr_slow_px=x["corr_slow_px"])
    return presets.preset("plex_3mm_matched", slabs=slabs, noise=(q.noise[0], n1), removal_residue=x["residue"], motion=dataclasses.replace(q.motion, event_rate=0.0))


def picture(e, x, seed=1):
    nd, sg, meta, grid = nets[e]; return as_print(acquire.acquire(scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), cam(x), (0.0, 0.0)), seed, Acquisition(), slabs=("deep",)).images["deep"])


def vector(d):
    return np.concatenate([d[g] for g in GROUPS])


sd = np.concatenate([v for v in GROUPS.values()]); real = [vector(deep_numbers(np.asarray(Image.open(C / f"{n}.png").convert("L")))) for n in ("sacconi", "singer", "terheyden")]
target = np.mean(real, 0); spread = np.maximum(np.std(real, axis=0, ddof=1), sd); at, i = {}, 0
for g, v in GROUPS.items():
    at[g] = slice(i, i + len(v)); i += len(v)
rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
if __name__ == "__main__":
    X, Y = [], []; keep = Path("/dev/shm/look2/deep_noise.json"); old = json.loads(keep.read_text()) if keep.exists() else []
    for k in range(int(sys.argv[1])):
        if k < len(old):
            z, e, y = old[k]
        else:
            z = np.clip(np.random.default_rng([15, k]).normal(size=len(names)), -1.7, 1.7).tolist() if k >= 3 else [0.0] * len(names); e = EYES[k % 3]
            x = {n: float(np.clip(V[n][0] + V[n][1] * c, *V[n][2:])) for n, c in zip(names, z)}; y = vector(deep_numbers(picture(e, x, 100 + k))).tolist(); old.append([z, e, y]); keep.write_text(json.dumps(old))
        X.append([*[float(e == f) for f in EYES], *z]); Y.append((np.array(y) - target) / spread)
    X, Y = np.array(X), np.array(Y); lam = np.diag([1e-6] * 3 + [2.0] * len(names)); B = np.linalg.solve(X.T @ X + lam, X.T @ Y); a, b = B[:3].mean(0), B[3:]
    from scipy.optimize import minimize
    f = lambda x: sum(rms(a[at[g]] + x @ b[:, at[g]]) for g in GROUPS) + 0.05 * float(x @ x)
    x = minimize(f, np.zeros(len(names)), method="Powell", bounds=[(-1.7, 1.7)] * len(names)).x
    print(f"{'':14s}  centre  best"); [print(f"{g:14s} {rms(a[at[g]]):6.2f} {rms(a[at[g]] + x @ b[:, at[g]]):6.2f}") for g in GROUPS]
    print({n: round(float(np.clip(V[n][0] + V[n][1] * c, *V[n][2:])), 4) for n, c in zip(names, x)})
