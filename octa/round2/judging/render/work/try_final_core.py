"""The judging core (final chain, no static noise) beside the specification's own runs of the final chain
(A7: 16 seeds behind the display of 3.11; A2 "frac_max8": 2 seeds, E3's display) on the bed-coded networks."""
import json, sys, time, resource
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import instrument_stats as st
import octa_render as R
sys.path.insert(0, str(st.MEASURE_CODE))
import measure_run as mr
OCTA = Path(__file__).resolve().parents[4]
NETS = OCTA / "design/judging_instrument/work/nets"
A = OCTA / "design/judging_instrument/answer_work/out"
KEYS = ["V", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "wide_fwhm_um", "ridge_fwhm_um"]
out = {}
for design in sys.argv[1:] or ["units"]:
    name = f"{design}_2001_3"
    a7 = json.loads((A / f"a7_gate_{name}.json").read_text())
    net = R.load_network(NETS / name)
    t = time.time()
    scene = R.build_scene(net, "angiovue_3mm", label_layers=False)
    print(name, "scene", round(time.time() - t, 1), "s", scene.seconds, flush=True)
    rows = []
    for seed in range(1, 17):
        shot = R.render(scene, seed, "all", floor=False)
        rows.append(mr.measure_scan({k: v.astype(np.float32) for k, v in shot.images.items()}, shot.device.pitch_um, shot.device.name)["superficial"])
    theirs = a7["rows"]
    out[name] = {}
    for key in KEYS:
        mine = np.array([r.get(key, np.nan) for r in rows], dtype=float)
        ref = np.array([r.get(key, np.nan) for r in theirs], dtype=float)
        out[name][key] = {"mine_mean": float(np.nanmean(mine)), "mine_sd": float(np.nanstd(mine, ddof=1)), "a7_mean": float(np.nanmean(ref)), "a7_sd": float(np.nanstd(ref, ddof=1))}
        print(f"  {key:28s} mine {np.nanmean(mine):8.4f} (sd {np.nanstd(mine, ddof=1):.4f})   A7 {np.nanmean(ref):8.4f} (sd {np.nanstd(ref, ddof=1):.4f})   difference in SD of a seed {(np.nanmean(mine) - np.nanmean(ref)) / max(np.nanstd(ref, ddof=1), 1e-9):+.2f}", flush=True)
    del scene
(Path(__file__).resolve().parents[1] / "out" / "final_core_against_a7.json").write_text(json.dumps(out, indent=1) + "\n")
print("peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
