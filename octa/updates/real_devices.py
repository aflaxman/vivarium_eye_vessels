"""One sheet of real en face OCTA of healthy eyes from open datasets, by device and slab."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

data, out = Path(sys.argv[1]), sys.argv[2]
aroma = data / "aroma/unpacked/AROMA_test/<name of a scan removed>"
aroma_sup = next(p for p in sorted(aroma.iterdir()) if p.name.endswith("_SuperficialAngioEnface__MRCC.png") or "sn0000__SuperficialAngioEnface__" in p.name or "sn0000_SuperficialAngioEnface__" in p.name)
aroma_deep = next((p for p in sorted(aroma.iterdir()) if "DeepAngioEnfaceProjectionRemoved__" in p.name or "DeepAngioEnface__" in p.name), None)
tiles = [
    ("Topcon Triton (swept source), 3 × 3 mm, superficial", "OCTAGON, CC BY-NC 4.0", data / "octagon/unpacked/OCTAGON2.0/health_labeled/30-39/1/ojo derecho/angio3superf.tif"),
    ("Topcon Triton (swept source), 3 × 3 mm, deep", "OCTAGON, CC BY-NC 4.0", data / "octagon/unpacked/OCTAGON2.0/health_labeled/30-39/1/ojo derecho/angio3prof.tif"),
    ("Zeiss PLEX Elite 9000 (swept source), 3 × 3 mm, superficial", "AROMA, CC BY 4.0", aroma_sup),
    ("Topcon Triton (swept source), 6 × 6 mm, superficial", "OCTAGON, CC BY-NC 4.0", data / "octagon/unpacked/OCTAGON2.0/health_labeled/30-39/1/ojo derecho/angio6superf.tif"),
    ("Topcon Triton (swept source), 6 × 6 mm, deep", "OCTAGON, CC BY-NC 4.0", data / "octagon/unpacked/OCTAGON2.0/health_labeled/30-39/1/ojo derecho/angio6prof.tif"),
    ("Zeiss PLEX Elite 9000, 3 × 3 mm, deep, projections removed", "AROMA, CC BY 4.0", aroma_deep),
]
side, gap, top, text_h = 620, 22, 70, 58
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 25)
sheet = Image.new("RGB", (gap + 3 * (side + gap), top + 2 * (side + text_h + gap)), "white")
draw = ImageDraw.Draw(sheet)
draw.text((gap, 20), "Real OCT angiograms of healthy eyes from open datasets: what the instrument model has to resemble", fill=(25, 25, 25), font=big)
for index, (title, source, path) in enumerate(tiles):
    left = gap + (index % 3) * (side + gap)
    upper = top + (index // 3) * (side + text_h + gap)
    draw.text((left, upper), title, fill=(25, 25, 25), font=font)
    draw.text((left, upper + 26), source, fill=(102, 102, 102), font=small)
    if path is None or not Path(path).exists():
        continue
    image = Image.open(path).convert("L")
    print(path.name[-60:], image.size)
    sheet.paste(image.resize((side, side), Image.LANCZOS), (left, upper + text_h))
sheet.save(out, optimize=True)
print(sheet.size)
