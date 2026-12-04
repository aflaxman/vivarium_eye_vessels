"""Peak grey of ridges by apparent width class, relative to the plateau: real sets and renderings."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
import measure, realdata

CLASSES = [(15, 22), (22, 30), (30, 45), (45, 70), (70, 200)]

def collect(pictures):
    rows = []
    for img, valid, um in pictures:
        core = measure.avascular_core(img, um, valid)
        floor = measure.background(img, core["mask"]).get("mean", 0.0)
        plateau = measure.vessel_plateau(img, um, valid)["plateau"]
        for r in measure.ridge_profiles(img, um, valid, floor=floor, plateau=plateau):
            rows.append((r["fwhm_um"], r["peak"] / plateau, r["peak"]))
    return np.array(rows)

def show(name, rows):
    line = "%-28s" % name
    for lo, hi in CLASSES:
        pick = (rows[:, 0] >= lo) & (rows[:, 0] < hi)
        line += "  %d-%d: %.2f (n=%d)" % (lo, hi, np.median(rows[pick, 1]) if pick.sum() > 4 else float("nan"), pick.sum())
    print(line)

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "real":
        sets = {"rose svc (avue 3mm)": realdata.rose1("SVC"), "edmond sup (avue 6mm)": realdata.edmond("Superficial")[:40],
                "octagon 3 sup (triton)": realdata.octagon(3, "superf"), "octagon 6 sup (triton)": realdata.octagon(6, "superf"),
                "aroma 3 sup (plex)": realdata.aroma(3, "superficial")[:40], "aroma 6 sup (plex)": realdata.aroma(6, "superficial")[:30]}
        for name, records in sets.items():
            pictures = []
            for rec in records:
                img, valid = realdata.picture(rec)
                pictures.append((img, valid, rec["um"]))
            show(name, collect(pictures))
    else:
        import interchange as ix, measure_render, octa_instrument as oi
        for preset_name, eye in (("angiovue_3mm", "eye2001_3mm"), ("angiovue_6mm_hd", "eye2001_6mm")):
            preset = oi.PRESETS[preset_name]
            nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
            out = oi.render(nodes, segments, measure_render.standin_layers(meta), preset, seed=1, rules=oi.STANDIN_SLABS, slabs=("superficial",))
            show("sim " + preset_name, collect([(out["slabs"]["superficial"]["picture"].astype(float), None, 1000 * preset.field_mm / preset.export_px)]))
