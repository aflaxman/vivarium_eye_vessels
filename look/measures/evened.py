"""A probe: pictures whose local mean and local spread are evened out in part.

    python evened.py OUT_FOLDER SHARE_OF_MEAN SHARE_OF_SPREAD SIGMA_PX NAME=PICTURE [...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import grey  # noqa: E402

out, of_mean, of_spread, sigma = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
out.mkdir(parents=True, exist_ok=True)
for given in sys.argv[5:]:
    name, path = given.split("=", 1)
    picture = grey(path).astype(float)
    mean = ndimage.gaussian_filter(picture, sigma, mode="reflect")
    spread = np.sqrt(np.maximum(ndimage.gaussian_filter(picture**2, sigma, mode="reflect") - mean**2, 1.0))
    m0, s0 = np.median(mean), np.median(spread)
    gain = (s0 / np.maximum(spread, 0.35 * s0)) ** of_spread
    done = m0 + (mean - m0) * (1.0 - of_mean) + (picture - mean) * gain
    low, top = np.percentile(done, [1.0, 99.7])
    done = np.clip((done - low) / (top - low), 0, 1)
    Image.fromarray(np.rint(255 * done).astype(np.uint8)).save(out / f"{name}.png")
