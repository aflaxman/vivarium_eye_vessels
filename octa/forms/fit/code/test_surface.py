"""A planted answer for the fit code alone (no rendering): rows are made up from known second-degree
responses of the statistics to the free numbers, a picture's own offset and noise; the "real" pictures are the
responses at a planted point. The joint fit over a set of scans and a set of regions has to return the point.

    run.sh test_surface.py      -> out/test_surface.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402

rng = np.random.default_rng(5)
device, form = "angiovue_3mm", "W-D17"
PLANT = {"cv": 0.52, "lnb": float(np.log(0.21)), "depth": 9.0, "smooth": 0.22, "lmax": 9.5, "pairs": 2.0, "dlum": 0.0}
SD = 1.0
checks = []


def check(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("ok   " if ok else "FAIL ") + name + (": " + detail if detail else ""), flush=True)


def make(name: str, whole: bool, pictures: int, per: int, noise: float) -> tuple:
    dims = fl.dims_of(form, whole)
    box = fl.box_of(device, form)
    stats = sf.COST[whole]
    unit = lambda t: np.array([2 * (t[d] - box[d][0]) / (box[d][1] - box[d][0]) - 1 for d in dims])  # noqa: E731
    lin = rng.normal(0, 1.0, (len(stats), len(dims)))
    quad = rng.normal(0, 0.25, (len(stats), len(dims)))
    cross = rng.normal(0, 0.15, (len(stats), len(dims), len(dims)))
    resp = lambda u: lin @ u + quad @ (u * u) + np.einsum("sab,a,b->s", np.triu(cross, 1), u, u)  # noqa: E731
    design = fl.master_design(device, form, whole, pictures * per // 2)
    rows, real = [], {}
    for i in range(pictures):
        key = f"p{i:02d}"
        a = rng.normal(0, 1.0, len(stats))
        real[key] = {"key": key, "part": "fit", **dict(zip(stats, (resp(unit(PLANT)) + a + rng.normal(0, 0.3 * noise, len(stats))).tolist()))}
        for j in range(per):
            theta = design[(i * per + j) % len(design)]
            y = resp(unit({**theta})) + a + rng.normal(0, noise, len(stats))
            rows.append({"key": key, "form": form, "theta": theta, **dict(zip(stats, y.tolist()))})
    return rows, real


for label, noise_scan, noise_region in (("little noise", 0.03, 0.06), ("the noise of real renderings", 0.3, 0.6)):
    data = {"rose1": make("rose1", True, 10, 8, noise_scan), "giarratano": make("giarratano", False, 21, 24, noise_region)}
    sf.real_rows = lambda name: data[name][1]
    sf.real_sd = lambda name, stat: SD
    surfaces = [sf.Surface(name, "x", form, "real", rows=data[name][0]) for name in ("rose1", "giarratano")]
    fit = sf.Fit(surfaces)
    rep = fit.report(boot=60)
    want = {"cv": PLANT["cv"], "B": float(np.exp(PLANT["lnb"])), "depth": PLANT["depth"], "smooth": PLANT["smooth"], "lmax": PLANT["lmax"]}
    for d, v in want.items():
        lo, hi = rep["interval"][d]
        width = fit.readable_box(d)[1] - fit.readable_box(d)[0]
        if label == "little noise":
            check(f"{label}: returned {d} within a twentieth of the box of the planted {v:.3g}", abs(rep["theta"][d] - v) <= 0.05 * width, f"{rep['theta'][d]:.3g} [{lo:.3g}, {hi:.3g}]")
        else:
            check(f"{label}: planted {d} = {v:.3g} lies in the returned interval", lo <= v <= hi, f"{rep['theta'][d]:.3g} [{lo:.3g}, {hi:.3g}]")
    check(f"{label}: the planted P has the lowest cost", min(rep["cost_by_pairs"], key=rep["cost_by_pairs"].get) == "2", str({k: round(v, 2) for k, v in rep["cost_by_pairs"].items()}))
# held numbers: with the lumen shifted in the regions' surface the fit must still run and move
moved = sf.Fit(surfaces, {"dlum": 1.0}).report(boot=0)
check("a fit with the thin lumens shifted by 1 um runs", np.isfinite(moved["cost"]), f"cost {moved['cost']:.2f}, B {moved['theta']['B']:.3g}")
failed = [c["name"] for c in checks if not c["ok"]]
(fl.OUT / "test_surface.json").write_text(json.dumps({"checks": checks, "failed": failed, "planted": PLANT, "returned": rep["theta"], "interval": rep["interval"]}, indent=1) + "\n")
print(f"{len(checks) - len(failed)} of {len(checks)} checks hold")
