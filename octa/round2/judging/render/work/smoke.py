"""Smoke run of the judging path: one units eye, three devices, both forms, labels."""
import sys, time, resource
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import instrument_stats as st
import octa_render as R
net = R.load_network(HERE / "units_ref" / "networks" / "9001_fovea3mm")
for name in sys.argv[1:] or ("angiovue_3mm", "triton_3mm", "plex_3mm"):
    t = time.time()
    scene = R.build_scene(net, name, loss_number=0.5)
    print(name, "scene", round(time.time() - t, 1), "s", scene.seconds, "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)
    for form in ("all", "loss"):
        t = time.time()
        shot = R.render(scene, 1, form)
        t_render = time.time() - t
        again = R.render(scene, 1, form)
        assert all((shot.images[s] == again.images[s]).all() for s in R.SLABS)
        t = time.time()
        lab = R.labels(scene, shot)
        t_lab = time.time() - t
        q = st.quick_floor_statistics({k: v.astype(np.float32) for k, v in shot.images.items()}, shot.device.pitch_um, name)
        for slab in R.SLABS:
            e = q[slab]
            print(f"  {form:4s} {slab:11s} V {e['V']:.0f} p99 {e.get('grey_p99', np.nan):.0f} median/V {e.get('grey_p50_rel', np.nan):.3f} black {e.get('grey_black_share', np.nan):.4f} zone mean {e.get('zone_mean_rel', np.nan):.3f} sd {e.get('zone_sd_rel', np.nan):.3f} black {e.get('zone_black_share', np.nan):.3f} ring {e.get('ring_mean_rel', np.nan):.3f} copy {e.get('pair_copy_of_wide_vessels', np.nan):.3f} on/beside {e.get('pair_deep_on_wide', np.nan):.0f}/{e.get('pair_deep_beside_wide', np.nan):.0f}")
        reg = {s: R.registration(lab[f"lumen_{s}"], shot.images[s]) for s in R.SLABS}
        print(f"  {form}: render {t_render:.2f} s, labels {t_lab:.2f} s, white {shot.record['white_v']:.3f}, registration " + "; ".join(f"{s} dx {r['dx']:+.2f} dy {r['dy']:+.2f} peak {r['peak']:.2f}" for s, r in reg.items()) + f"; visible sup {int(lab['visible_superficial'].sum())} of {int(lab['centreline_superficial'].sum())}, deep {int(lab['visible_deep'].sum())} of {int(lab['centreline_deep'].sum())}; traced fraction {lab['traced_superficial'].mean():.3f}", flush=True)
    del scene
print("peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
