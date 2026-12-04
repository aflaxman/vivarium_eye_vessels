import sys
from pathlib import Path
import numpy as np
from PIL import Image
root = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
tiles = []
for slab in ["SVC", "DVC", "SVC_DVC"]:
    d = root / "ROSE-1" / slab / "train" / "img"
    p = sorted(d.iterdir())[2]
    a = np.asarray(Image.open(p).convert("L"))
    print(slab, p.name, a.shape, "p1,50,99", np.percentile(a, [1, 50, 99]), "frac0 %.3f frac255 %.3f" % ((a == 0).mean(), (a == 255).mean()))
    print(" corner bottom-left 40x40 mean", a[264:, :40].mean(), "corner top-right", a[:40, 264:].mean())
    tiles.append(a)
sheet = np.concatenate(tiles, axis=1)
Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save(out / "look_rose1_train03_native_x2.png")
# average of all SVC images to find the icon
acc = []
for slab in ["SVC", "DVC", "SVC_DVC"]:
    stack = []
    for part in ["train", "test"]:
        for p in sorted((root / "ROSE-1" / slab / part / "img").iterdir()):
            stack.append(np.asarray(Image.open(p).convert("L"), dtype=float))
    stack = np.array(stack)
    sd = stack.std(axis=0); mean = stack.mean(axis=0)
    acc.append(np.concatenate([mean, sd * 2], axis=1))
    low = sd < 0.35 * np.median(sd)
    ys, xs = np.nonzero(low)
    print(slab, len(stack), "low-variance pixels", low.sum(), "bbox", (ys.min(), ys.max(), xs.min(), xs.max()) if low.any() else None)
Image.fromarray(np.clip(np.concatenate(acc, axis=0), 0, 255).astype(np.uint8)).save(out / "look_rose1_mean_sd.png")
