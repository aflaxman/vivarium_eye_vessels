"""First look at the ROSE-O labels (restricted data: numbers only, nothing is copied).
Run with python -I: the files are untrusted input."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.io import loadmat

root = Path(sys.argv[1])
for split in ("train", "test"):
    base = root / split
    names = sorted(p.stem for p in (base / "gt" / "junctions").glob("*.tif"))
    print(split, len(names), names[:5])
    for name in names[:2]:
        for rel in ("img/SVC/{}.tif", "img/IVC/{}.png", "img/DVC/{}.tif", "gt/vessel/{}.png", "gt/vessel/SCC/{}.tif", "gt/vessel/DCC/{}.tif", "gt/vessel/WRCC/{}.png", "gt/FAZ/{}.png", "gt/junctions/{}.tif"):
            path = base / rel.format(name)
            if not path.exists():
                print("   missing", rel.format(name))
                continue
            image = Image.open(path)
            array = np.asarray(image)
            values, counts = np.unique(array, return_counts=True)
            shown = dict(zip(values.tolist()[:8], counts.tolist()[:8])) if len(values) <= 8 else f"{len(values)} values {array.min()}..{array.max()} mean {array.mean():.1f}"
            print("  ", rel.format(name), image.mode, array.shape, array.dtype, shown)
        mat = loadmat(base / "gt" / "junctions" / f"{name}.mat")
        for key, value in mat.items():
            if key.startswith("__"):
                continue
            value = np.asarray(value)
            print("   mat", key, value.shape, value.dtype, value[:4].tolist() if value.ndim <= 2 and value.size else "")
