import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
from PIL import Image
import interchange as ix
import labels, measure_render, octa_instrument as oi

preset = oi.PRESETS[sys.argv[1]]
eye = sys.argv[2]
nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
layers = measure_render.standin_layers(meta)
out = oi.render(nodes, segments, layers, preset, seed=1)
t = time.time()
table = labels.response(preset, cache=Path(__file__).resolve().parent / f"response_{preset.name}.json")
print("response table %.1f s" % (time.time() - t))
print(" lumen", table["lumen_um"]); print(" width", [round(w, 1) for w in table["width_um"]]); print(" peak ", [round(w, 2) for w in table["peak"]])
um = 1000 * preset.field_mm / preset.export_px
for slab in ("superficial", "deep_complex", "all"):
    t = time.time()
    lab = labels.make(out, layers, preset, slab, meta=meta, table=table)
    dt = time.time() - t
    print(slab, "labels in %.1f s" % dt)
    print("  lumen share %.3f  visible share %.3f  not seen %d" % (lab["lumen"].mean() / 255, lab["visible"].mean(), lab["perfused_not_seen"]))
    for name in labels.POLICIES:
        share = lab[name].mean()
        print("  %-16s share %.3f  network length %.1f mm/mm2" % (name, share, lab[name + "_length_mm_per_mm2"]))
    print("  centreline length %.1f mm/mm2; kinds %s; beds %s" % (labels.length_per_area(lab["centreline"]["line"], um), np.unique(lab["kind"], return_counts=True), np.unique(lab["bed"], return_counts=True)))
    print("  zone network px %d graded px %d; replica px %d; motion px %d; blink %d" % (lab.get("zone_network", np.zeros(1)).sum(), lab["zone_graded"].sum(), lab["replica"].sum(), (lab["motion_lines"] > 0).sum(), lab["blink"].sum()))
    if slab == "superficial":
        pic = out["slabs"][slab]["picture"]
        rgb = np.stack([pic] * 3, -1)
        over = rgb.copy(); over[lab["visible"]] = (0.5 * over[lab["visible"]] + 0.5 * np.array([255, 80, 80])).astype(np.uint8)
        kind = np.zeros_like(rgb); kind[lab["kind"] == 1] = (230, 60, 60); kind[lab["kind"] == 2] = (70, 110, 240); kind[lab["kind"] == 3] = (120, 200, 120)
        sheet = np.concatenate([rgb, over, np.stack([lab["lumen"]] * 3, -1), kind, np.stack([lab["octa500_large"] * 255] * 3, -1).astype(np.uint8), np.stack([lab["centreline"]["line"] * 255] * 3, -1).astype(np.uint8)], axis=1)
        Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save(Path(__file__).resolve().parent / "labels_test.png")
