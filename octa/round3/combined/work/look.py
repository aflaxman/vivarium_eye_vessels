"""look.py OUT.png OUT.json PREFIX_A PREFIX_B : two eyes through the fixed renderer of this round (octa/round3/render_v1; triton_3mm and
plex_3mm, form "all", superficial and deep slab) beside one real OCTAGON scan (Topcon Triton) and one real AROMA scan (Zeiss PLEX
Elite), and the count of bright centres of the deep slab (the sprouts designer's counter, round2/sprouts/work/deep_pictures.measure:
maxima of the picture smoothed over 25 um that stand 2 robust SD above its smoothing over 150 um, per mm2 outside 0.5 mm of the
fovea) on the real deep slabs of both sets and on the rendered ones. No file name of a real scan is written (AROMA's hold subject
codes). OCTAGON and AROMA are in no test part."""
import glob, json, os, sys, time
import numpy as np
from PIL import Image

OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
sys.path.insert(0, OCTA + "round3/render_v1")
sys.path.insert(0, OCTA + "round2/sprouts/work")
sys.path.insert(0, OCTA + "twigs/code")
import octa_render as R
import deep_pictures as DP
import spokes as SK


def bed_spread(img, um):
    """The twig experiment's counter (octa/twigs/code/spokes.measure): brightness of the capillary lines that cross circles about the
    fovea and its robust spread between crossings, in units of the wide-vessel level V; medians over the circles."""
    res = SK.measure(np.asarray(img, float), um)
    rows = [c for c in res["circles"].values() if c.get("counted")]
    val = lambda key: float(np.nanmedian([c[key] for c in rows])) if rows else None
    return dict(bed_brightness_V=val("bed_brightness_median"), spread_between_crossings_V=val("bed_brightness_sd_median"), vessels_that_stand_out_per_circle=val("stand_out"), thin_ones=val("stand_out_thin"),
                by_circle_mm={str(k): dict(spread=c["bed_brightness_sd_median"], stand_out=c["stand_out"], stand_out_thin=c["stand_out_thin"]) for k, c in res["circles"].items() if c.get("counted")})

out_png, out_json, prefixes = sys.argv[1], sys.argv[2], sys.argv[3:]
octagon = sorted(glob.glob(OCTA + "data/octagon/unpacked/OCTAGON2.0/health_labeled/*/*/*/angio3prof.tif"))
aroma_deep, aroma_sup = [], []
for folder in sorted(glob.glob(OCTA + "data/aroma/unpacked/AROMA_train/*/")):
    import re
    files = [f for f in glob.glob(glob.escape(folder) + "*") if "3mmx3mm" in f and f.endswith(".png")]
    deep = [f for f in files if re.search(r"sn\d+_DeepAngioEnfaceProjectionRemoved__[A-Za-z]+__", f)]
    sup = [f for f in files if re.search(r"sn\d+_SuperficialAngioEnface__[A-Za-z]+__", f)]
    if deep and sup:
        aroma_deep.append(sorted(deep)[0]); aroma_sup.append(sorted(sup)[0])
grey = lambda path: np.asarray(Image.open(path).convert("L"))
result = {"counter": "round2/sprouts/work/deep_pictures.measure, key bright_node_per_mm2", "real": {}, "rendered": {}}
rows = [DP.measure(grey(f)) for f in octagon]
result["real"]["OCTAGON deep slab, 3 mm, healthy"] = dict(scans=len(rows), **DP.summary(rows)["bright_node_per_mm2"])
rows = [DP.measure(grey(f)) for f in aroma_deep[:60] if grey(f).shape[0] == grey(f).shape[1]]
result["real"]["AROMA deep slab with projections removed, 3 mm (first 60 training folders, every quality grade)"] = dict(scans=len(rows), **DP.summary(rows)["bright_node_per_mm2"]) if rows else "no scan found"
print("real scans:", len(octagon), len(aroma_deep), flush=True)
shots = {}
for prefix in prefixes:
    net = R.load_network(prefix)
    for dev in ("triton_3mm", "plex_3mm"):
        t = time.time()
        scene = R.build_scene(net, dev)
        full = R.render(scene, seed=1, form="all")
        shots[(prefix, dev)] = {k: np.asarray(full.images[k]) for k in ("superficial", "deep")}
        if dev == "triton_3mm":  # how even the bed is (coordinator's note of 13:11, section 2): forms "all" and "loss"
            lost = R.render(scene, seed=1, form="loss")
            result.setdefault("bed_spread", {})[f"{os.path.basename(prefix)} {dev}"] = {"all": bed_spread(full.images["superficial"], 9.375), "loss": bed_spread(lost.images["superficial"], 9.375)}
        m = DP.measure(shots[(prefix, dev)]["deep"])
        result["rendered"][f"{os.path.basename(prefix)} {dev} form all"] = dict(bright_node_per_mm2=m["bright_node_per_mm2"], alignment_150um=m["alignment_150um"], radial_cos2=m["radial_cos2"], seconds=round(time.time() - t, 1))
        print(os.path.basename(prefix), dev, round(time.time() - t, 1), "s", {k: round(v, 3) for k, v in m.items()}, flush=True)
# sprouts as delivered through the same renderer, numbers only
sp = OCTA + "round2/sprouts/networks/eye6001_3mm_fovea"
scene = R.build_scene(R.load_network(sp), "triton_3mm")
full, lost = R.render(scene, seed=1, form="all"), R.render(scene, seed=1, form="loss")
result["bed_spread"]["sprouts as delivered, eye 6001, triton_3mm"] = {"all": bed_spread(full.images["superficial"], 9.375), "loss": bed_spread(lost.images["superficial"], 9.375)}
m = DP.measure(np.asarray(full.images["deep"]))
result["rendered"]["sprouts as delivered eye6001 triton_3mm form all"] = dict(bright_node_per_mm2=m["bright_node_per_mm2"], alignment_150um=m["alignment_150um"], radial_cos2=m["radial_cos2"])
result["bed_spread"]["real, from the twig experiment's log (unverified, one agent's work)"] = {"Triton": 0.078, "AngioVue": 0.097, "lobules": 0.085, "fitted": 0.055}
try:
    rows = [bed_spread(grey(f.replace("angio3prof", "angio3superf")), 9.375) for f in octagon[:12]]
    result["bed_spread"]["real OCTAGON superficial, 12 healthy scans, same call"] = dict(spread_between_crossings_V=float(np.nanmedian([r["spread_between_crossings_V"] for r in rows if r["spread_between_crossings_V"] is not None])), bed_brightness_V=float(np.nanmedian([r["bed_brightness_V"] for r in rows if r["bed_brightness_V"] is not None])))
except Exception as error:
    result["bed_spread"]["real OCTAGON superficial"] = f"not measured: {error}"
json.dump(result, open(out_json, "w"), indent=1)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(4, 1 + len(prefixes), figsize=(5 * (1 + len(prefixes)), 20))
real = [("real OCTAGON (Triton), superficial", grey(octagon[3].replace("angio3prof", "angio3superf"))), ("real OCTAGON (Triton), deep", grey(octagon[3])),
        ("real AROMA (PLEX Elite), superficial", grey(aroma_sup[1])), ("real AROMA (PLEX Elite), deep, projections removed", grey(aroma_deep[1]))]
for r, (title, img) in enumerate(real):
    axes[r, 0].imshow(img, cmap="gray", vmin=0, vmax=255); axes[r, 0].set_title(title, fontsize=10)
    dev, slab = ("triton_3mm", "plex_3mm")[r // 2], ("superficial", "deep")[r % 2]
    for c, prefix in enumerate(prefixes):
        axes[r, c + 1].imshow(shots[(prefix, dev)][slab], cmap="gray", vmin=0, vmax=255)
        axes[r, c + 1].set_title(f"combined {os.path.basename(prefix)[:8]}, {dev}, {slab}, every capillary", fontsize=10)
for ax in axes.ravel():
    ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(out_png, dpi=60)
print(json.dumps(result["real"])); print("wrote", out_png)
