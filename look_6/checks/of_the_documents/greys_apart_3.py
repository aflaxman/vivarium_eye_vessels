"""greys_apart_3.py FOLDER EYE[,EYE] ... : the standard deviation of the mean grey of the tissue 0.15 mm and more from the rim of the
dark middle, corner left out, over the pictures pk_EYE.png and pk_EYE_deep.png of a folder."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S = Path("SCRATCH")
sys.path.insert(0, str(S / "rows_w3/deep/scripts"))
import scatter
def grey(p, far=150.0, corner=True):
    im = np.asarray(Image.open(p).convert("L")).astype(float)
    if im.shape != (300, 300):
        im = np.asarray(Image.open(p).convert("L").resize((300, 300), Image.LANCZOS)).astype(float)
    m, um = scatter.middle(im / 255.0)
    r = np.where(m, -1.0, nd.distance_transform_edt(~m) * um)
    keep = r >= far
    if corner: keep &= ~scatter.CORNER
    return im[keep].mean()
folder, eyes = Path(sys.argv[1]), [int(e) for e in sys.argv[2].split(",")]
for slab, suffix in (("up", ""), ("deep", "_deep")):
    v = np.array([grey(folder / f"pk_{e}{suffix}.png") for e in eyes])
    print(folder, slab, np.round(v, 1), "mean", round(v.mean(), 1), "sd", round(v.std(ddof=1), 2))
