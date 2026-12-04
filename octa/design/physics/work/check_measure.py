"""Overlay of what the measurements pick (core disc, wide-vessel pixels, ridge windows) on real pictures."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
from PIL import Image, ImageDraw
import measure, realdata

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
which = sys.argv[2]
sets = {
    "open": [("octagon3sup", realdata.octagon(3, "superf")[5]), ("octagon3deep", realdata.octagon(3, "prof")[5]),
             ("octagon6sup", realdata.octagon(6, "superf")[5]), ("aroma3sup", realdata.aroma(3, "superficial")[3]),
             ("aroma3deep", realdata.aroma(3, "deep")[3]), ("cardiff", realdata.cardiff()[7]), ("edmond_sup", realdata.edmond("Superficial")[4]),
             ("edmond_deep", realdata.edmond("Deep")[4])],
    "rose": [("rose_svc", realdata.rose1("SVC")[4]), ("rose_dvc", realdata.rose1("DVC")[4]), ("rose_both", realdata.rose1("SVC_DVC")[4])],
}[which]
for name, rec in sets:
    img, valid = realdata.picture(rec)
    t = time.time()
    m = measure.measure_picture(img, rec["um"], valid)
    dt = time.time() - t
    core = measure.avascular_core(img, rec["um"], valid)
    plat = measure.vessel_plateau(img, rec["um"], valid)
    scale = 3
    rgb = np.stack([img] * 3, axis=-1).astype(np.uint8)
    rgb[plat["mask"]] = (0.5 * rgb[plat["mask"]] + 0.5 * np.array([255, 60, 60])).astype(np.uint8)
    rgb[core["mask"]] = (0.6 * rgb[core["mask"]] + 0.4 * np.array([60, 160, 255])).astype(np.uint8)
    rgb[~valid] = (255, 255, 0)
    big = Image.fromarray(rgb).resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST)
    draw = ImageDraw.Draw(big)
    for r in m["_ridge_list"]:
        colour = (60, 255, 60) if r.get("isolated") else (255, 160, 0)
        half = 0.5 * measure.WINDOW_UM / rec["um"]
        y0, x0 = r["y"] - half * r["dy"], r["x"] - half * r["dx"]
        y1, x1 = r["y"] + half * r["dy"], r["x"] + half * r["dx"]
        draw.line([(x0 * scale + scale / 2, y0 * scale + scale / 2), (x1 * scale + scale / 2, y1 * scale + scale / 2)], fill=colour, width=1)
    big.save(out / f"check_{name}.png")
    print(name, rec["key"], img.shape, "%.2fs" % dt)
    print("  gap r um %.0f  plateau %.1f (n=%d, core=%s, p995 %.1f)" % (m["core"]["gap_radius_um"], m["plateau"]["plateau"], m["plateau"]["pixels"], m["plateau"]["from_core"], m["plateau"]["p995"]))
    b = m["background"]
    print("  background mean %.1f sd %.1f n %d  acf x1 %.2f x2 %.2f y1 %.2f y2 %.2f rowshare %.2f colshare %.2f" % (b["mean"], b["sd"], b["pixels"], b["acf_x1"], b["acf_x2"], b["acf_y1"], b["acf_y2"], b["row_share"], b["col_share"]))
    print("  grey", {k: round(v, 3) for k, v in m["grey"].items()})
    print("  ridges", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in m["ridges"].items()})
    print("  lines rows", {k: v for k, v in m["lines"]["rows"].items() if not k.endswith("excess")}, "cols", {k: v for k, v in m["lines"]["cols"].items() if k in ("bright", "dark", "breaks", "low_correlation_lines", "median_correlation")})
    print("  spectrum high/low %.4f aniso %.2f" % (m["spectrum"]["high_over_low"], m["spectrum"]["anisotropy"]))
