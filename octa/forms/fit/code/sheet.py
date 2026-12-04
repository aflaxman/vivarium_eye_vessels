"""A sheet for people: check pictures beside the renderings of their layouts under the fitted forms.

    run.sh sheet.py      -> sheets/check_forms.png   (Giarratano check regions and parts of OCTAGON check eyes only;
                                                      no ROSE-1 picture is read here)
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

LABELS = ("spec", "fit:W-D17", "fit:W-I1", "fit:W-light")
TITLE = {"spec": "specification's preset (not fitted)", "fit:W-D17": "D17 + I2, fitted", "fit:W-I1": "I1 + I2, fitted", "fit:W-light": "light's form + I2, fitted"}
picks = [("giarratano", "hand_w", i, None) for i in L.items("giarratano", "check")[:4]] + [("octagon", "self_w", i, (slice(40, 200), slice(150, 310))) for i in L.items("octagon", "check")[:2]]
fig, axes = plt.subplots(len(picks), 2 + len(LABELS), figsize=(3.0 * (2 + len(LABELS)), 3.05 * len(picks)))
for r, (name, kind, item, crop) in enumerate(picks):
    device = fl.DEVICE[name]
    path = fl.OUT / f"check_forms__{device}.json"
    forms = json.loads(path.read_text()) if path.exists() else {}
    real = L.rd.read_grey(item["slabs"]["superficial"])
    layout = L.load_layout(L.layout_path(name, item["key"], kind))
    crop = (slice(None), slice(None)) if crop is None else crop
    r0, c0 = (crop[0].start or 0), (crop[1].start or 0)
    size = layout.pixels if crop[0].start is None else crop[0].stop - crop[0].start
    ax = axes[r, 0]
    ax.imshow(real[crop], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    ax.set_title(f"real: {'Giarratano check region ' + item['key'] if name == 'giarratano' else 'OCTAGON check eye ' + item['key'] + ' (part)'}", fontsize=8)
    ax = axes[r, 1]
    ax.set_facecolor("black")
    wide = layout.per_piece["wide"]
    fat = ~wide & (layout.lumen_um > 9.0)
    for sel, colour, lw in ((~wide & ~fat, "white", 0.6), (fat, "#56b4e9", 1.1), (wide, "#ffb000", 1.6)):
        seg = np.stack([np.stack([layout.ax[sel] - c0, layout.ay[sel] - r0], axis=1), np.stack([layout.bx[sel] - c0, layout.by[sel] - r0], axis=1)], axis=1)
        ax.add_collection(LineCollection(seg, colors=colour, linewidths=lw))
    ax.set_xlim(0, size)
    ax.set_ylim(size, 0)
    ax.set_aspect("equal")
    ax.set_title(f"layout ({'hand' if kind.startswith('hand') else 'tracer'}; blue: lumen over 9 um; orange: wide)", fontsize=8)
    scene = F.layout_scene(layout, device, rules=(F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device]), keep_cover=False)
    for n, label in enumerate(LABELS):
        ax = axes[r, 2 + n]
        if label in forms:
            form, shown, _ = fl.form_of(device, forms[label]["form"], forms[label]["theta"], C.display_of(name), scene.device.smooth_px)
            img = F.acquire(scene, form, 1, shown, gain_v=fl.gain_of(form, scene.slab[1]))["image"]
            ax.imshow(img[crop], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(f"rendered: {TITLE[label]}", fontsize=8)
    for ax in axes[r]:
        ax.set_xticks([])
        ax.set_yticks([])
fig.suptitle("Check pictures (not fitted on) beside the renderings of their layouts under the fitted forms (seed 1). AngioVue: hand tracings of Giarratano's regions 22 to 25;\nTriton: the tracer's lines of two OCTAGON check eyes. Thin stretches have lumens from the width of their own ridge in the real picture. One floor and display per export.", fontsize=9)
fig.tight_layout(rect=(0, 0, 1, 0.95))
out = fl.FIT / "sheets" / "check_forms.png"
fig.savefig(out, dpi=110)
print(out)
