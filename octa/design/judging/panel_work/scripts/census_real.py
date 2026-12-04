"""Census of the real 3 mm slabs that may enter the panel (read only; python -I).

OCTAGON healthy 3 mm (angio3superf.tif, angio3prof.tif) and AROMA 3 mm superficial and deep.
Prints container format, mode, size, grey statistics, and whether R=G=B.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DATA = Path(sys.argv[1])


def describe(path: Path) -> str:
    with Image.open(path) as image:
        fmt, mode, size = image.format, image.mode, image.size
        info = {k: v for k, v in image.info.items() if k in ("dpi", "compression", "jfif", "progressive", "quality")}
        array = np.asarray(image)
    grey_equal = array.ndim == 2 or bool((array[..., 0] == array[..., 1]).all() and (array[..., 1] == array[..., 2]).all())
    grey = array if array.ndim == 2 else array[..., 0]
    return f"{fmt:5s} {mode:5s} {size} bytes={path.stat().st_size:7d} mean={grey.mean():6.1f} sd={grey.std():5.1f} min={grey.min()} max={grey.max()} zero={np.mean(grey == 0):.3f} sat={np.mean(grey == 255):.3f} rgb_equal={grey_equal} shape={array.shape} {info}"


root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
print("== OCTAGON healthy 3 mm")
for path in sorted(root.glob("*/*/*/angio3*.tif")):
    print("/".join(path.parts[-4:]), "|", describe(path))
