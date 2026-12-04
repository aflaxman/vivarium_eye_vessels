"""probe_look.py : the probe of the coordinator's note of 14:21: eye 6001 as it is, and without the drawn pieces under 15 and under 20 um and
without the bed of the nerve fibre layer, superficial slab through octa/round3/render_v1 (triton_3mm, form "all"), beside a real OCTAGON scan."""
import glob, json, sys
import numpy as np
from PIL import Image
OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
RC = OCTA + "round3/combined/"
sys.path.insert(0, OCTA + "round3/render_v1"); sys.path.insert(0, OCTA + "twigs/code")
import octa_render as R
import spokes as SK
def spread(img):
    res = SK.measure(np.asarray(img, float), 9.375)
    rows = [c for c in res["circles"].values() if c.get("counted")]
    return dict(spread_between_crossings_V=float(np.nanmedian([c["bed_brightness_sd_median"] for c in rows])), bed_brightness_V=float(np.nanmedian([c["bed_brightness_median"] for c in rows])),
                vessels_that_stand_out_per_circle=float(np.nanmedian([c["stand_out"] for c in rows])), share_of_crossings_within_20deg_of_the_radius=float(np.nanmedian([c["all_share_within_20deg"] for c in rows])), cos2_of_all_crossings=float(np.nanmedian([c["all_cos2_mean"] for c in rows])))
octagon = sorted(glob.glob(OCTA + "data/octagon/unpacked/OCTAGON2.0/health_labeled/*/*/*/angio3superf.tif"))
real = np.asarray(Image.open(octagon[3]).convert("L"))
shots, numbers = {}, {"real OCTAGON, 12 scans (medians)": {}}
rows = [spread(np.asarray(Image.open(f).convert("L"))) for f in octagon[:12]]
numbers["real OCTAGON, 12 scans (medians)"] = {k: float(np.nanmedian([r[k] for r in rows])) for k in rows[0]}
for name, prefix in (("as it is", RC + "networks/eye6001_3mm_fovea"), ("without drawn pieces under 15 um and the nerve fibre bed", RC + "work/probe/eye6001_under15"), ("without drawn pieces under 20 um and the nerve fibre bed", RC + "work/probe/eye6001_under20")):
    scene = R.build_scene(R.load_network(prefix), "triton_3mm")
    full = R.render(scene, seed=1, form="all")
    shots[name] = np.asarray(full.images["superficial"])
    numbers["combined eye 6001, " + name] = spread(shots[name])
    print(name, numbers["combined eye 6001, " + name], flush=True)
json.dump(numbers, open(RC + "measured/probe_note_1421.json", "w"), indent=1)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 4, figsize=(24, 12))
panels = [("real OCTAGON (Triton), superficial", real)] + [("combined eye 6001, " + k, v) for k, v in shots.items()]
for c, (title, img) in enumerate(panels):
    axes[0, c].imshow(img, cmap="gray", vmin=0, vmax=255); axes[0, c].set_title(title, fontsize=9)
    n = img.shape[0]; q = n // 4
    axes[1, c].imshow(img[n // 2 - q: n // 2 + q, n // 2 - q: n // 2 + q], cmap="gray", vmin=0, vmax=255); axes[1, c].set_title("the middle 1.5 mm", fontsize=9)
for ax in axes.ravel():
    ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(RC + "sheets/look4_probe_eye6001_triton.png", dpi=55); print("wrote sheet"); print(json.dumps(numbers["real OCTAGON, 12 scans (medians)"]))
