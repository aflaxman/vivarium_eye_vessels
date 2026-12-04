"""A real slab and a rendered one with the crossings of MY counter drawn in: red = at or above T 0.60, yellow =
0.50 to 0.60, small grey = below (all in units of my own plateau). OCTAGON only; no ROSE picture."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent.parent
TWIGS = HERE.parent
sys.path.insert(0, str(HERE / "code"))
sys.path.insert(0, str(TWIGS.parent / "design/judging_instrument/measure_code"))
import mycount as M
import realdata as rd
real = [s for s in rd.scans("triton_3mm") if s["key"] == "30-39_1_L"][0]
items = [("real: OCTAGON 30-39_1_L, Triton 3 mm, superficial", np.asarray(Image.open(real["slabs"]["superficial"]).convert("L")).astype(float)), ("rendered: lobules 6005 as specified, Triton 3 mm", np.asarray(Image.open(HERE / "work/renders/lobules/triton_3mm/eye6005__T0__loss.png")).astype(float)), ("rendered: lobules 6005 under T6+T3@20", np.asarray(Image.open(HERE / "work/renders/lobules/triton_3mm/eye6005__T6+T3@20__loss.png")).astype(float))]
S = 3
sheet = Image.new("RGB", (len(items) * (320 * S + 10) + 10, 320 * S + 36), (25, 25, 25))
draw = ImageDraw.Draw(sheet)
for k, (name, img) in enumerate(items):
    res = M.measure(img, 9.375)
    x0, y0 = 10 + k * (320 * S + 10), 26
    sheet.paste(Image.fromarray(img.astype(np.uint8)).resize((320 * S, 320 * S), Image.BICUBIC).convert("RGB"), (x0, y0))
    cr, cc = res["picture"]["centre_row"], res["picture"]["centre_col"]
    for r in M.RADII_MM:
        rad = 1000 * r / 9.375 * S
        draw.ellipse([x0 + (cc + 0.5) * S - rad, y0 + (cr + 0.5) * S - rad, x0 + (cc + 0.5) * S + rad, y0 + (cr + 0.5) * S + rad], outline=(70, 110, 160))
    n = {t: 0 for t in ("0.50", "0.60")}
    for c in res["crossings"]:
        px, py = x0 + (c["col"] + 0.5) * S, y0 + (c["row"] + 0.5) * S
        if c["persistence"] >= 0.6:
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], outline=(255, 60, 60), width=2)
        elif c["persistence"] >= 0.5:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(255, 220, 0), width=1)
    counts = M.counts(res)
    draw.text((x0, 6), name + "   at or above 0.60 on 0.6/0.8/1.0/1.2 mm: " + "/".join("%.0f" % counts[c]["0.60"] for c in ("0.60", "0.80", "1.00", "1.20")) + "; 0.50: " + "/".join("%.0f" % counts[c]["0.50"] for c in ("0.60", "0.80", "1.00", "1.20")), fill=(230, 230, 230))
sheet.save(HERE / "sheets" / "my_counter_marked.png")
print("wrote", HERE / "sheets" / "my_counter_marked.png", sheet.size)
