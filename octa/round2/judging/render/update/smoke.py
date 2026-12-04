"""Quick look at the new forms on the synthetic network of the tests (a minute)."""
import importlib.util, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import octa_render as R
sys.path.append(str(HERE.parent))
spec = importlib.util.spec_from_file_location("test_render_v1", HERE.parent / "test_render.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
assert T.R is R
for name in ("angiovue_3mm", "triton_3mm"):
    net = T.synthetic()
    dev = T.small(name)
    t0 = time.time()
    scene = R.build_scene(net, dev, trains=True)
    print(name, "scene", round(time.time() - t0, 1), "s", scene.seconds, "forms", R.forms_of(scene), "trains", scene.counts.get("trains"))
    for form in ("all", "loss", "vl", "vlb", "vl", "all"):
        t0 = time.time()
        shot = R.render(scene, 3, form)
        sup = shot.linear["superficial"]
        print(f"   {form:4s} {time.time() - t0:5.2f} s  V gain {shot.record['plateau_gain']:.3f} white {shot.record['white_v']:.3f}  sup mean {sup.mean():.4f} p50 {np.median(sup):.4f} p99 {np.percentile(sup, 99):.3f}  deep mean {shot.linear['deep'].mean():.4f}")
    lab = R.labels(scene, R.render(scene, 3, "vlb"))
    print("   labels", len(lab), "visible share sup", round(float(lab["visible_superficial"].sum() / max(lab["centreline_superficial"].sum(), 1)), 3))
    # trains with every weight nought must give the signals of the scene
    tr = scene.trains
    keep = tr["place_weight"].copy()
    tr["place_weight"][:] = 0
    scene.cache.pop(("train_signals", 3), None)
    sig = R._train_signals(scene, 3, R.form_device(dev, "vlb"))
    print("   trains with weight 0 against the scene's signals: max difference", [float(np.abs(a - b).max()) for a, b in zip(sig, scene.signals["all"])])
    tr["place_weight"][:] = keep
    scene.cache.pop(("train_signals", 3), None)
    # noise-free capillary under trains: mean and CV along the mesh
    a = R.render(scene, 3, "vl", floor=False, tails=False, speckle=False)
    b = R.render(scene, 3, "vlb", floor=False, tails=False, speckle=False)
    cap = lab["centreline_superficial_capillary_bed1"] & ~(lab["lumen_superficial_large_bed1"] > 0)
    va, vb = a.linear["superficial"][cap], b.linear["superficial"][cap]
    print(f"   capillary centre lines without speckle: vl mean {va.mean():.4f} cv {va.std() / va.mean():.3f}; vlb mean {vb.mean():.4f} cv {vb.std() / vb.mean():.3f}; ratio of means {vb.mean() / va.mean():.3f}")
print("gains: largest of 8 looks", round(R.plateau_gain(0.60, 8.0, 1), 3), round(R.plateau_gain(0.35, 8.0, 3), 3), "| 1.3 looks", round(float(R.looks_gain(0.60, 1.3, 1)), 3), round(float(R.looks_gain(0.35, 1.3, 3)), 3), "| log-normal 0.45, 8:", round(R.plateau_gain(0.45, 8.0), 3), "fill", round(R.mean_fill(), 4))
