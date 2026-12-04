"""Experiment E1: the thin-volume law with Su's published B and a short effective axial gate.

Runs the unchanged thin-volume prototype (design/physics/proto, read only) through the measuring
judge's bench code (judging_instrument/measure_code/bench.py, read only) for sets of
(beam FWHM, B, axial gate) that the judge's grid did not hold. For each set:
  - noise-free lone vessels: ridge reading over the plateau, width at half height;
  - noisy pieces of 100 um read as Mo 2016 read them: mean widening over Mo's lumens, slope;
  - Su's chip (channels 17 um deep, 8 to 64 um wide) at sampling steps of 11.5, 17.4, 23.0 um.

    python e1_bench.py OUT.json "beam,B,gate" ["beam,B,gate" ...]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(sys.argv[1])
COMBOS = [tuple(float(v) for v in a.split(",")) for a in sys.argv[2:]]
sys.argv = [sys.argv[0], "physics"]  # the judge's bench module reads the prototype's name from argv
CODE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/measure_code")
sys.path.insert(0, str(CODE))
import bench  # noqa: E402

LUMENS = [3.6, 5.0, 6.0, 6.5, 7.0, 8.0, 10.0, 14.2, 20.0, 30.0, 38.7]
MO_MEAN, MO_SD = 14.2, 6.3


def mo_weights(lumens: np.ndarray) -> np.ndarray:
    """Weights that make the lumens distributed like Mo's 273 segments (gamma with their mean and SD)."""
    from scipy import stats

    shape = (MO_MEAN / MO_SD) ** 2
    scale = MO_SD**2 / MO_MEAN
    edges = np.concatenate([[lumens[0] - 0.5 * (lumens[1] - lumens[0])], 0.5 * (lumens[1:] + lumens[:-1]), [lumens[-1] + 0.5 * (lumens[-1] - lumens[-2])]])
    w = np.diff(stats.gamma.cdf(edges, shape, scale=scale))
    return w / w.sum()


def weighted(rows: list[dict]) -> dict:
    lumen = np.array([r["lumen_um"] for r in rows])
    widening = np.array([r["widening_derivative_um"] for r in rows])
    w = mo_weights(lumen)
    mean = float((w * widening).sum())
    slope = float(np.polyfit(lumen, widening, 1, w=np.sqrt(w))[0])
    return {"mean_over_lumens_like_mo_um": mean, "slope_um_per_um": slope, "by_lumen": {str(l): float(x) for l, x in zip(lumen, widening)}}


def su(changes: dict) -> dict:
    widths = [8.0, 12.0, 24.0, 32.0, 64.0]
    scans = 96
    by_step = {}
    for step in (11.5, 17.4, 23.0):
        field = scans * step / 1000.0
        ch = {**bench.geometry_changes(field, scans), "volumes": 1, **changes}
        nodes = pd.DataFrame({"x": [9.0, 9.1], "y": [9.0, 9.1], "depth": [0.05, 0.05]})
        segments = pd.DataFrame({"a": [0], "b": [1], "radius": [0.003], "kind": [3], "bed": [1], "flow": [np.nan], "speed": [np.nan]})
        meta = {"field": {"centre": [0.0, 0.0], "side": field}, "avascular_zone_outline_deg_mm": []}
        values = {}
        for width in widths:
            got = []
            for shift in np.linspace(0.0, step, 7)[:-1]:
                res = bench.shot(nodes, segments, meta, "angiovue_3mm", 0, bench.CLEAN, ch, layer_model="uniform", phantom=[{"x_um": float(shift), "width_um": width, "top_um": 40.0, "bottom_um": 57.0}], slabs=("all",))
                pic = np.asarray(res["linear"]["all"], dtype=float)
                got.append(pic[pic > 0.5 * pic.max()])
            values[width] = float(np.concatenate(got).mean())
        by_step[str(step)] = values
    return {
        "relative_to_64um_at_11.5": {str(int(w)): by_step["11.5"][w] / by_step["11.5"][64.0] for w in widths},
        "plateau_64um_by_step_relative": {s: by_step[s][64.0] / by_step["11.5"][64.0] for s in by_step},
    }


results = json.loads(OUT.read_text()) if OUT.exists() else {}
for beam, b, gate in COMBOS:
    key = f"beam{beam:g}_B{b:g}_gate{gate:g}"
    if key in results:
        continue
    start = time.time()
    changes = {"beam_fwhm_um": beam, "overlap_b": b, "axial_fwhm_um": gate}
    clean = bench.vessel_tables(LUMENS, "angiovue_3mm", strengths=bench.CLEAN, changes=changes, readings=("picture", "enlarged"))
    noisy = bench.vessel_tables(LUMENS, "angiovue_3mm", strengths=bench.NOISY, changes=changes, seeds=(1, 2), piece_um=100.0, readings=("enlarged",))["enlarged"]
    entry = {
        "beam_fwhm_um": beam,
        "overlap_b": b,
        "axial_fwhm_um": gate,
        "lone_vessel_reading_over_plateau": {str(r["lumen_um"]): round(r["reading_over_plateau"], 4) for r in clean["picture"]},
        "lone_vessel_peak_over_plateau": {str(r["lumen_um"]): round(r["peak_over_plateau"], 4) for r in clean["picture"]},
        "lone_vessel_fwhm_um": {str(r["lumen_um"]): round(r["fwhm_um"], 2) for r in clean["picture"]},
        "clean_enlarged_as_mo": weighted(clean["enlarged"]),
        "noisy_pieces_enlarged_as_mo": {**weighted(noisy), "smallest_piece_um": float(min(r["derivative_um_min"] for r in noisy)), "sd_within_a_lumen_um": float(np.mean([r["derivative_um_sd"] for r in noisy]))},
        "su": su({"overlap_b": b, "axial_fwhm_um": gate, "beam_fwhm_um": beam}),
    }
    entry["seconds"] = round(time.time() - start, 1)
    results[key] = entry
    OUT.write_text(json.dumps(results, indent=1, default=float) + "\n")
    lone = entry["lone_vessel_reading_over_plateau"]
    print(key, "lone 5/6/6.5/7/8 um:", lone["5.0"], lone["6.0"], lone["6.5"], lone["7.0"], lone["8.0"], "| Mo noisy mean", round(entry["noisy_pieces_enlarged_as_mo"]["mean_over_lumens_like_mo_um"], 2), "slope", round(entry["noisy_pieces_enlarged_as_mo"]["slope_um_per_um"], 3), "| Su 8/12/24/32:", [round(entry["su"]["relative_to_64um_at_11.5"][k], 3) for k in ("8", "12", "24", "32")], "plateau by step", {k: round(v, 3) for k, v in entry["su"]["plateau_64um_by_step_relative"].items()}, f"| {entry['seconds']} s", flush=True)
