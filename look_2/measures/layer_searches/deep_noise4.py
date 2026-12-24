"""The grain of the deep picture once more, now also by its form (threads or dots), on saved networks.
python deep_noise3.py run FOLDER FIRST LAST WORKER WORKERS NET.pkl ...      then: python deep_noise3.py fit FOLDER OUT.json [weight:GROUP=W] [fix:NAME=V]"""
import pickle
from whole_camera import *
from PIL import Image
from deep_search import numbers
from deep_fit import targets
from numbers14 import as_print
from deep_signs import G, signs
from worms import worms
from worms2 import form
from scipy.optimize import minimize
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"); H6 = json.loads((C / "look2p/dv13.json").read_text())["h6"]; BASE = {**json.loads((C / "package_v2/instrument_3/trial/settings_2.json").read_text()), **{n[2:]: v for n, v in H6.items() if n.startswith("c:")}}
V = {"noise.1.offset": ("lin", 0.03, 0.022, -0.03, 0.14), "noise.1.scale": ("log", 0.0085, 0.4, 0.002, 0.04), "noise.1.scale_per_um": ("log", 0.05, 0.6, 0.005, 0.25), "noise.1.corr_fast_px": ("lin", 0.65, 0.16, 0.25, 1.2), "noise.1.corr_slow_px": ("lin", 0.52, 0.15, 0.2, 1.1), "slabs.deep.gain": ("lin", 0.97, 0.08, 0.7, 1.3), "slabs.deep.top": ("lin", 14.5, 2.0, 8.0, 26.0), "removal_residue": ("lin", 0.12, 0.08, 0.0, 0.5)}
val = lambda n, z: float(np.clip(V[n][1] + V[n][2] * z if V[n][0] == "lin" else V[n][1] * np.exp(V[n][2] * z), *V[n][3:]))


def extra(pic):
    p = pic.astype(float); s = signs(p); return {"worms": worms(p)[:6], "greys inside": worms(p)[6:], "form": form(p), "by depth": s["by depth"], "ground": s["ground"], "contrast": s["contrast"], "voids": s["voids"]}


def of_prints():
    v = [extra(G(C / "controls_deep" / f"{n}.png")) for n in ("sacconi", "singer", "terheyden", "zheng")]; least = {"worms": [18, 25, 10, 3, 20, 1.0], "greys inside": [.06, .10, .08, .08, .3, 1.8], "form": [.08, .9, 1.2, .015, .05, .4, 1.0, .02, .02], "by depth": [3.0, 2.0, 1.8, 1.8, 1.8], "ground": [1.0, .4, .012, 1.5], "contrast": [.03, .008, .03], "voids": [6, 2.0, .8, .12]}; return {g: (np.mean([q[g] for q in v], 0), np.maximum(np.std([q[g] for q in v], 0, ddof=1), least[g])) for g in least}


if __name__ == "__main__":
    folder = Path(sys.argv[2])
    if sys.argv[1] == "run":
        folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7]); nets = [pickle.load(open(p, "rb")) for p in sys.argv[7:]]
        for k in range(first, last):
            if k % workers != worker or (folder / f"{k}.json").exists() or (folder / f"{k}.failed").exists():
                continue
            z = np.clip((1.0 if k < 60 else 0.7) * np.random.default_rng([22, k]).normal(size=len(V)), -1.8, 1.8) if k >= len(nets) else np.zeros(len(V)); x = {n: val(n, c) for n, c in zip(V, z)}; s = {**BASE, **x, "slabs.deep.top": ("ZEISS_IPL", -x["slabs.deep.top"]), "noise.1.top": ("ZEISS_IPL", -x["slabs.deep.top"])}; pic = as_print(pictures(nets[k % len(nets)], camera_of(s), 900 + k, ("deep",))["deep"]); q = folder / f"{k}.png"; Image.fromarray(pic).save(q); 
            try:
                (folder / f"{k}.json").write_text(json.dumps({"z": z.tolist(), "net": k % len(nets), "numbers": {g: np.asarray(v, float).tolist() for g, v in {**numbers(pic, q), **extra(pic)}.items()}}))
            except Exception as why:  # noqa: BLE001
                print(k, type(why).__name__, flush=True); (folder / f"{k}.json").unlink(missing_ok=True); (folder / f"{k}.failed").write_text(type(why).__name__)
        raise SystemExit
    o = sys.argv[4:]; weight = {k: float(v) for k, v in (q[7:].split("=") for q in o if q.startswith("weight:"))}; fixed = {k: float(v) for k, v in (q[4:].split("=") for q in o if q.startswith("fix:"))}
    m, sd, groups = targets(); m, sd = dict(m), dict(sd); P = of_prints()
    for g, (a, b) in P.items():
        m[g], sd[g] = a, b
    old = [json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))]; groups = [g for g in [*groups, *P] if g in old[0]["numbers"]]; names = list(V); X = np.array([r["z"] for r in old]); nn = max(r["net"] for r in old) + 1; E = np.array([[float(r["net"] == i) for i in range(nn)] for r in old]); Y, at = [], {}
    for g in groups:
        y = np.clip((np.array([r["numbers"][g] for r in old], float) - m[g]) / sd[g], -12, 12); y = np.where(np.isfinite(y), y, np.nanmean(y, 0)); i = sum(a.shape[1] for a in Y); at[g] = slice(i, i + y.shape[1]); Y.append(y)
    Y = np.concatenate(Y, 1); pairs = [(i, j) for i in range(len(names)) for j in range(i) if {names[i], names[j]} <= {"noise.1.offset", "noise.1.scale", "noise.1.scale_per_um", "noise.1.corr_fast_px", "noise.1.corr_slow_px"}]; row = lambda x: np.concatenate([np.full(nn, 1 / nn), x, x**2 - 1, [x[i] * x[j] for i, j in pairs]]); A = np.array([np.concatenate([e, row(x)[nn:]]) for e, x in zip(E, X)]); pen = np.diag([1e-6] * nn + [1.0] * len(names) + [4.0] * (len(names) + len(pairs))); K = np.linalg.inv(A.T @ A + pen); B = K @ A.T @ Y; left = Y - A @ B; own = (left**2).sum(0) / max(len(old) - np.trace(A @ K @ A.T), 5.0); print(len(old), "runs,", f"{100 * (1 - (left**2).sum() / ((Y - E @ np.linalg.lstsq(E, Y, rcond=None)[0]) ** 2).sum()):.0f} % explained in the sample")

    def cost(x):
        a = row(x); z = a @ B; var = float(a @ K @ a) * own; return sum(weight.get(g, 1.0) * np.sqrt(np.mean(z[at[g]] ** 2 + var[at[g]])) for g in groups)

    lim = [(-1.7, 1.7)] * len(names)
    for n, v in fixed.items():
        c = (v - V[n][1]) / V[n][2] if V[n][0] == "lin" else np.log(v / V[n][1]) / V[n][2]; lim[names.index(n)] = (c, c)
    x = min((minimize(cost, np.clip(s, [a for a, _ in lim], [b for _, b in lim]), method="L-BFGS-B", bounds=lim) for s in (np.zeros(len(names)), *(0.8 * np.random.default_rng(i).normal(size=len(names)) for i in range(8)))), key=lambda r: r.fun).x; r = lambda z, g: float(np.sqrt(np.mean(z[at[g]] ** 2))); here = np.array([((BASE[n][1] * -1 if isinstance(BASE[n], (list, tuple)) else BASE[n]) - V[n][1]) / V[n][2] if V[n][0] == "lin" else np.log((BASE[n]) / V[n][1]) / V[n][2] for n in names]); z0, z1 = row(np.clip(here, -2, 2)) @ B, row(x) @ B; print(f"{'':14s} as h6   best"); [print(f"{g:14s} {r(z0, g):6.2f} {r(z1, g):6.2f}") for g in groups]; print(f"{'mean':14s} {np.mean([r(z0, g) for g in groups]):6.2f} {np.mean([r(z1, g) for g in groups]):6.2f}")
    best = {n: round(val(n, c), 5) for n, c in zip(names, x)}; print(best, "\n as h6:", {n: BASE[n] for n in names}); Path(sys.argv[3]).write_text(json.dumps(best))
