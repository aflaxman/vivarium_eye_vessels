"""Do the real exports carry marks (logos, scale bars, annotations, borders)?  (python -I)

Per source and slab: the SD of each pixel over the images (a mark is a pixel that does not vary),
the mean image, statistics of the outermost rows and columns, and a montage of native pixels.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)


def grey(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("L"), dtype=np.uint8)


def group(name: str, paths: list[Path]) -> None:
    stack = np.stack([grey(p) for p in paths]).astype(float)
    sd = stack.std(axis=0)
    mean = stack.mean(axis=0)
    n, h, w = stack.shape
    print(f"== {name}: {n} images of {h}x{w}")
    print("  pixels with SD < 2 over images:", int((sd < 2).sum()), " SD < 5:", int((sd < 5).sum()), " min SD:", round(float(sd.min()), 2))
    low = np.argwhere(sd < 5)
    if len(low):
        print("  low-SD bounding box rows", low[:, 0].min(), low[:, 0].max(), "cols", low[:, 1].min(), low[:, 1].max())
    for label, line in (("row 0", stack[:, 0, :]), ("row 1", stack[:, 1, :]), ("row -1", stack[:, -1, :]), ("row -2", stack[:, -2, :]),
                        ("col 0", stack[:, :, 0]), ("col 1", stack[:, :, 1]), ("col -1", stack[:, :, -1]), ("col -2", stack[:, :, -2]),
                        ("interior", stack[:, 20:-20, 20:-20])):
        print(f"  {label:9s} mean {line.mean():6.1f} sd {line.std():5.1f} zero {np.mean(line == 0):.3f}")
    Image.fromarray(np.clip(sd * 3, 0, 255).astype(np.uint8)).save(OUT / f"{name}_pixel_sd_x3.png")
    Image.fromarray(mean.astype(np.uint8)).save(OUT / f"{name}_mean.png")
    cols = 6
    rows = int(np.ceil(min(n, 18) / cols))
    canvas = np.zeros((rows * (h + 4), cols * (w + 4)), np.uint8) + 128
    for i in range(min(n, 18)):
        r, c = divmod(i, cols)
        canvas[r * (h + 4) : r * (h + 4) + h, c * (w + 4) : c * (w + 4) + w] = stack[i].astype(np.uint8)
    Image.fromarray(canvas).save(OUT / f"{name}_montage.png")


root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
group("octagon_superf", sorted(root.glob("*/*/*/angio3superf.tif")))
group("octagon_prof", sorted(root.glob("*/*/*/angio3prof.tif")))
table = json.loads(Path(sys.argv[3]).read_text())
good = {r["id"] for r in table if r["field"] == "3mm" and r["grades"].get("Global quality") == "Good"}
sup, deep = [], []
for part in ("AROMA_train", "AROMA_test"):
    for folder in sorted(p for p in (DATA / "aroma/unpacked" / part).iterdir() if p.is_dir()):
        if hashlib.sha256(folder.name.encode()).hexdigest()[:8] not in good:
            continue
        for p in folder.iterdir():
            if "(3mmx3mm)" in p.name and "_SuperficialAngioEnface__" in p.name:
                sup.append(p)
            if "(3mmx3mm)" in p.name and "_DeepAngioEnfaceProjectionRemoved__" in p.name:
                deep.append(p)
with Image.open(sup[0]) as im:
    print("AROMA example:", im.format, im.mode, im.size, {k: v for k, v in im.info.items() if k != "icc_profile"})
group("aroma_superficial", sup)
group("aroma_deep", deep)
