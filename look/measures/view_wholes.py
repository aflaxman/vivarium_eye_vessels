"""My own view: whole pictures above, the surroundings of the dark centre below, greys of one print.

    python view_wholes.py OUT.png NAME=PICTURE [...]      (at most four)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from greys2 import at_the_tissue  # noqa: E402
from make_tiles import grey  # noqa: E402

reference = grey(str(HERE.parent / "controls_19" / "terheyden.png"))
out, given = sys.argv[1], [g.split("=", 1) for g in sys.argv[2:]]
W = 660
sheet = Image.new("L", (len(given) * (W + 8), 2 * W + 34), 70)
pen = ImageDraw.Draw(sheet)
for k, (name, path) in enumerate(given):
    raw = grey(path)
    picture = at_the_tissue(raw, reference)
    soft = ndimage.gaussian_filter(raw.astype(float), 9.0)
    window = np.full(soft.shape, np.inf)
    window[80:220, 80:220] = soft[80:220, 80:220]
    i, j = np.unravel_index(window.argmin(), soft.shape)
    dark = ndimage.gaussian_filter(raw.astype(float), 3.0) < 0.55 * np.median(soft)
    label, _ = ndimage.label(dark)
    if label[i, j] and (label == label[i, j]).sum() > 250:
        i, j = (int(round(v)) for v in ndimage.center_of_mass(label == label[i, j]))
    y, x = min(max(i - 75, 0), 150), min(max(j - 75, 0), 150)
    sheet.paste(Image.fromarray(picture).resize((W, W), Image.BICUBIC), (k * (W + 8), 0))
    sheet.paste(Image.fromarray(picture[y : y + 150, x : x + 150]).resize((W, W), Image.BICUBIC), (k * (W + 8), W + 26))
    pen.text((k * (W + 8) + 6, W + 7), name, fill=240)
sheet.save(out)
print(out, sheet.size)
