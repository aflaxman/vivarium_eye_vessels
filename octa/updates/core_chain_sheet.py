"""Sheet: a real Triton 3 mm scan beside the two instrument prototypes and the core chain of the
instrument specification, all on the same simulated network (design 'units', eye 2001).
Real pictures: OCTAGON (open set). No restricted picture is read."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

N = Path(sys.argv[1])
J = N / "octa/design/judging_instrument"
REAL = N / "octa/data/octagon/unpacked/OCTAGON2.0/health_labeled/10-19/3/ojo derecho"
E6 = J / "spec_work/e6"
NOM = J / "work/renders/nominal"
CORE = "triton_3mm_2beds_B0.32_ceil96_gain1.25_localnone_black0__units_2001_3__c45_flow__s1__{}.png"
columns = [
    ("Real scan (Triton, healthy eye)", {"superficial": REAL / "angio3superf.tif", "deep": REAL / "angio3prof.tif"}),
    ("Prototype A: thin volume", {s: NOM / f"physics/triton_3mm/units_2001_3__asis__s1__{s}.png" for s in ("superficial", "deep")}),
    ("Prototype B: picture plane", {s: NOM / f"export/triton_3mm/units_2001_3__asis__s1__{s}.png" for s in ("superficial", "deep")}),
    ("New core chain (specification)", {s: E6 / CORE.format(s) for s in ("superficial", "deep")}),
]
TILE, PAD, HEAD, SIDE = 480, 14, 64, 150
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
W = SIDE + len(columns) * (TILE + PAD) + PAD
H = HEAD + 2 * (TILE + PAD) + PAD
sheet = Image.new("RGB", (W, H), "#ffffff")
draw = ImageDraw.Draw(sheet)
for c, (title, files) in enumerate(columns):
    x = SIDE + PAD + c * (TILE + PAD)
    draw.text((x, 18), title, fill="#191919", font=font)
    for r, slab in enumerate(("superficial", "deep")):
        picture = Image.open(files[slab]).convert("L")
        side = min(picture.size)
        picture = picture.crop((0, 0, side, side)).resize((TILE, TILE), Image.LANCZOS)
        sheet.paste(picture, (x, HEAD + r * (TILE + PAD)))
for r, slab in enumerate(("Superficial slab", "Deep slab")):
    draw.text((PAD, HEAD + r * (TILE + PAD) + TILE // 2 - 26), slab.split()[0], fill="#191919", font=font)
    draw.text((PAD, HEAD + r * (TILE + PAD) + TILE // 2 + 4), "slab", fill="#666666", font=small)
sheet.save(N / "octa/updates/core_chain_sheet.png")
print(sheet.size, [str(f) for _, d in columns for f in d.values() if not f.exists()])
