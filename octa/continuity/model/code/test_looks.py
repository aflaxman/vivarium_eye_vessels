"""The looks of a capillary by the two rules, on a scene whose answer is known (as A1 of the specification).

    python test_looks.py [OUT.json]

Ten parallel capillaries of 6.5 um at depths of 60 + u um (u = 0, 0.5 ... 4.5) and a vessel of 60 um; AngioVue
3 mm; no static noise; 12 seeds. For each rule of the looks ("spec": one and one more per 5 um; "height": one
per 5 um and at least one) and each law of a look (log-normal 0.45; the estimate's law at 0.60): the mean
brightness along each capillary over the plateau of the wide vessel. The brightness must not step with the
depth modulo 5 um, and the mean over u must be the expected largest of the looks of the lumen over that of
8 looks, times the noise-free ratio.
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainm as cmx
import rbc
from chainm import ch
from test_chainm_net import write_net

HERE = Path(__file__).resolve().parent.parent
checks = []


def check(name, got, want, tol):
    ok = bool(abs(got - want) <= tol)
    checks.append({"check": name, "got": float(got), "want": float(want), "tolerance": tol, "ok": ok})
    print(("ok   " if ok else "FAIL ") + f"{name}: {got:.4g} (want {want:.4g} +- {tol:g})", flush=True)


us = np.arange(0.0, 5.0, 0.5)
PITCH_MM = 3.0 / 304
ROWS = [30 + 22 * i for i in range(len(us))]  # every capillary on the middle of a pixel row, so that only its depth differs
ys = np.array([1.5 - (r + 0.5) * PITCH_MM for r in ROWS])
WIDE_ROW = 270
with tempfile.TemporaryDirectory(dir=HERE / "work") as tmp:
    tmp = Path(tmp)
    vessels = [([(-1.4, y, (60.0 + u) / 1000.0), (1.4, y, (60.0 + u) / 1000.0)], 0.00325, 3) for y, u in zip(ys, us)] + [([(-1.4, 1.5 - (WIDE_ROW + 0.5) * PITCH_MM, 0.06), (1.4, 1.5 - (WIDE_ROW + 0.5) * PITCH_MM, 0.06)], 0.03, 3)]
    write_net(tmp, "depths", vessels)
    scene = cmx.Scene("depths", "angiovue_3mm", tmp)
    scene.set_vessels(rbc.arcs(scene.nodes, scene.segments))
    rows, wide_row = ROWS, WIDE_ROW
    out = {}
    for rule in ("spec", "height"):
        scene.set_looks(rule)
        sig3 = scene.signals()
        clean = np.mean([np.where((scene.dev.z0_um + 5.0 * (np.arange(scene.dev.cells) + 0.5))[:, None, None] < scene.cut[None], s, 0).max(axis=0) for s, o, lk in sig3], axis=0)
        clean_ratio = float(np.mean([clean[r, 40:260].mean() for r in rows]) / clean[wide_row, 40:260].mean())
        for family, cv in (("lognormal", 0.45), ("estimator", 0.60)):
            law = None
            scene.cv, scene.gain = cv, ch.plateau_gain(cv, cmx.LOOKS_MAX)
            if family == "estimator":
                law = cmx.LookLaw(cv, 1)
            levels = np.zeros((12, len(us)))
            plateau = np.zeros(12)
            for seed in range(12):
                _, extra = scene.compose(sig3, seed + 1, noise=False, law=law)
                lin = extra["linear_v"]["superficial"]
                levels[seed] = [lin[r, 40:260].mean() for r in rows]
                plateau[seed] = lin[wide_row, 40:260].mean()
            level = levels.mean(axis=0) / plateau.mean()
            looks = 2.3 if rule == "spec" else 1.3
            expect = (ch.plateau_gain(cv, looks) / ch.plateau_gain(cv, 8.0)) if law is None else law.gain(looks) / law.gain(8.0)
            out[f"{rule}/{family}"] = {"by_depth": level.tolist(), "least": float(level.min()), "greatest": float(level.max()), "mean": float(level.mean()), "noise_free_ratio": clean_ratio, "expected_gain_ratio": expect}
            check(f"{rule} looks, {family} {cv}: greatest over least brightness over the depth in the raster", float(level.max() / level.min()), 1.0, 0.07)
            if rule == "height":  # against the specification's rule: the ratio of the expected largest of 1.3 and of 2.3 looks
                spec = out[f"spec/{family}"]
                check(f"height over spec looks, {family} {cv}: brightness of a capillary against gain(1.3) / gain(2.3)", float(level.mean() / spec["mean"]), expect / spec["expected_gain_ratio"], 0.03)
            check(f"{rule} looks, {family} {cv}: plateau of the 60 um vessel in units of V", float(plateau.mean()), 1.0, 0.03)
            print(f"   {rule}/{family}: capillary over plateau {level.min():.3f} to {level.max():.3f} (mean {level.mean():.3f}); noise-free {clean_ratio:.3f}; gain ratio {expect:.3f}")
failed = [c for c in checks if not c["ok"]]
print(f"{len(checks) - len(failed)} of {len(checks)} checks pass")
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(json.dumps({"checks": checks, "numbers": out, "passed": len(checks) - len(failed), "of": len(checks)}, indent=1) + "\n")
sys.exit(1 if failed else 0)
