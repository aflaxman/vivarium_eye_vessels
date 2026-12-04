"""A sheet of deep slabs: a real one (OCTAGON, Triton), lobules 6001 as specified and under the recommended
rule, and where the two differ; the same for sprouts 6001. No ROSE picture."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent.parent
TWIGS = HERE.parent
sys.path.insert(0, str(TWIGS.parent / "design/judging_instrument/measure_code"))
import realdata as rd
real = [s for s in rd.scans("triton_3mm") if s["key"] == "20-29_2_L"][0]
R = HERE / "work" / "renders"
tiles = [("real deep slab (OCTAGON 20-29_2_L, Triton 3 mm)", np.asarray(Image.open(real["slabs"]["deep"]).convert("L")))]
for design in ("lobules", "sprouts"):
    a = np.asarray(Image.open(R / design / "triton_3mm" / "eye6001__T0__loss__deep.png")).astype(int)
    b = np.asarray(Image.open(R / design / "triton_3mm" / "eye6001__T6+T3@20__loss__deep.png")).astype(int)
    diff = np.clip(b - a, 0, 255)
    print(design, "deep slab: pixels brighter by more than 40 grey under the rule:", int((b - a > 40).sum()), "| darker by more than 40:", int((a - b > 40).sum()), "| mean grey", a.mean().round(1), "->", b.mean().round(1))
    tiles += [(f"{design} 6001, deep slab, as specified", a), (f"{design} 6001, deep slab, T6+T3@20", b), (f"{design}: brighter under the rule (difference)", diff)]
w = 320 * 2
sheet = Image.new("L", (4 * (w + 8) + 8, 2 * (w + 28) + 8), 30)
draw = ImageDraw.Draw(sheet)
order = [tiles[1], tiles[2], tiles[3], tiles[0], tiles[4], tiles[5], tiles[6]]
for k, (name, img) in enumerate(order):
    x, y = 8 + (k % 4) * (w + 8), 8 + (k // 4) * (w + 28)
    draw.text((x, y), name, fill=220)
    sheet.paste(Image.fromarray(np.asarray(img, dtype=np.uint8)).resize((w, w), Image.NEAREST), (x, y + 16))
sheet.save(HERE / "sheets" / "deep_slabs_6001.png")
print("wrote", HERE / "sheets" / "deep_slabs_6001.png")
