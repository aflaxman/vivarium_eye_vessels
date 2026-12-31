"""patch_sharp.py IN_DIR OUT_DIR MOST UM SIGMA_UM [POWER]: every deep picture of IN_DIR with a sharpness that changes from place to place: at a place the share w of the picture is
its own under a bell of SIGMA_UM, w = MOST x u ** POWER with u a smooth number from 0 to 1 over UM (own for every picture). A trial on finished pictures only."""
import glob, os, sys, zlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.special import ndtr
src, out, most, um, sigma = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]); power = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0; os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(src + "/pk_*_deep.png")):
    a = np.asarray(Image.open(f), float); u = 3000.0 / a.shape[0]; rng = np.random.default_rng([zlib.crc32(os.path.basename(f).encode()), 77])
    n = nd.gaussian_filter(rng.standard_normal(a.shape), um / 2.355 / u, mode="wrap"); n = ndtr(n / n.std()); w = most * n ** power
    Image.fromarray(np.clip(np.rint((1 - w) * a + w * nd.gaussian_filter(a, sigma / u, mode="reflect")), 0, 255).astype(np.uint8)).save(f"{out}/{os.path.basename(f)}")
    up = f.replace("_deep.png", ".png"); os.path.exists(up) and Image.open(up).save(f"{out}/{os.path.basename(up)}")
