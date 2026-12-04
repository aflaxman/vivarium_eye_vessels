"""Experiment: why is the deep PLEX slab of the physics prototype nearly empty on the new networks?

    python diag_physics.py DESIGN EYE DEVICE SLAB SEED MODE OUT.png     MODE: nominal | saturated (speeds hidden: every lumen at full response)

Prints the noise-free signal of the slab (vessels in place, plateau of a wide vessel = 1), the thickness of the slab
in depth bins, and the flow response of the capillaries of each bed."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "physics"))
import design_layers as dl
import octa_instrument as oi
import render_physics as rp

design, eye, device, slab, seed, mode, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6], sys.argv[7]
preset = oi.PRESETS[rp.PRESET[device]]
nodes, segments, meta = dl.load_network(design, eye)
layers = rp.PanelLayers(dl.DesignLayers(design, eye), 3.0)
response = oi.flow_response(segments["speed"].to_numpy(float), preset)
for bed in range(5):
    m = ((segments["bed"] == bed) & (segments["kind"] == 3)).to_numpy()
    if m.any():
        print(f"  bed {bed} capillaries: flow response median {np.median(response[m]):.2f}, 10th percentile {np.percentile(response[m], 10):.2f}, 90th {np.percentile(response[m], 90):.2f}; speed median {np.nanmedian(segments['speed'].to_numpy()[m]):.2f} mm/s")
if mode == "saturated":
    segments = segments.assign(speed=np.nan)
oi.INNER_BOTTOM_UM = 240.0
name = {"superficial": "superficial", "deep": "deep_complex"}[slab]
r = oi.render(nodes, segments, layers, preset, centre=(0.0, 0.0), seed=seed, strengths=oi.Strengths(), slabs=(name,), rules=rp.RULES[device])
entry = r["slabs"][name]
sig = entry["signal"]
print(f"{design} {eye} {device} {slab} {mode}: noise-free signal of the slab: median {np.median(sig):.3f}, 90th {np.percentile(sig, 90):.3f}, 99th {np.percentile(sig, 99):.3f}, max {sig.max():.3f}")
print(f"   slab thickness in bins of 5 um: median {np.median(entry['mask'].sum(axis=0)):.0f} (5 to 95 %: {np.percentile(entry['mask'].sum(axis=0), 5):.0f} to {np.percentile(entry['mask'].sum(axis=0), 95):.0f})")
pic = entry["picture"]
print(f"   picture: mean {pic.mean():.1f}, 50th {np.percentile(pic, 50):.0f}, 99th {np.percentile(pic, 99):.0f}; decorrelation before export: median {np.median(entry['decorrelation']):.3f}, 99th {np.percentile(entry['decorrelation'], 99):.3f}")
Image.fromarray(pic).save(out)
