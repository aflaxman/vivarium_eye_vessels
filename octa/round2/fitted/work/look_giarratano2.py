"""A few traced regions at large scale, image above tracing (development part only)."""
import sys
import numpy as np
from pathlib import Path
from PIL import Image

D = Path(sys.argv[1]); out = sys.argv[2]; ids = [int(v) for v in sys.argv[3].split(",")]
k = 7
W = 91 * k + 8
sheet = Image.new("L", (len(ids) * W, 2 * W), 60)
for n, i in enumerate(ids):
    assert 1 <= i <= 30
    img = np.asarray(Image.open(D / "original_images" / f"{i}.tif").convert("L"))
    lab = np.asarray(Image.open(D / "segmented_images" / f"{i}.png").convert("L")) > 0
    sheet.paste(Image.fromarray(img).resize((91 * k, 91 * k), Image.BICUBIC), (n * W, 0))
    sheet.paste(Image.fromarray((lab * 255).astype(np.uint8)).resize((91 * k, 91 * k), Image.NEAREST), (n * W, W))
sheet.save(out)
