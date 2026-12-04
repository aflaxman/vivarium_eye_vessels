"""First look at the real training pictures and labels (training parts only).
Giarratano goes to grader/work; everything of ROSE goes to restricted/grader/ and nowhere else."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
import gpaths as g

ds = g.harness_datasets()

def up(a, k):
    return np.kron(a, np.ones((k, k), dtype=a.dtype))

def grey(img):
    return np.round(255 * np.clip(img, 0, 1)).astype(np.uint8)

def rgb_overlay(img, mask, colour):
    out = np.stack([grey(img)] * 3, axis=-1).astype(float)
    for c in range(3):
        out[..., c] = np.where(mask, 0.45 * out[..., c] + 0.55 * colour[c], out[..., c])
    return out.astype(np.uint8)

gi = ds.load("giarratano", "train")
rows = []
for s in [gi[0], gi[1], gi[9], gi[16]]:
    k = 6
    a = np.stack([up(grey(s.image), k)] * 3, axis=-1)
    b = np.stack([up((s.target * 255).astype(np.uint8), k)] * 3, axis=-1)
    c = up(rgb_overlay(s.image, s.target, (255, 60, 60)).reshape(91, 91, 3).transpose(2, 0, 1), 1)
    c = np.stack([up(rgb_overlay(s.image, s.target, (255, 60, 60))[..., i], k) for i in range(3)], axis=-1)
    rows.append(np.concatenate([a, b, c], axis=1))
    print("giarratano", s.sid, s.image.shape, "label fraction %.3f" % s.target.mean(), "grey mean %.3f sd %.3f" % (s.image.mean(), s.image.std()), "levels", len(np.unique(s.image)))
Image.fromarray(np.concatenate(rows, axis=0)).save(g.WORK / "look_giarratano_train.png")

rs = ds.load("rose1_svc", "train")
rd = ds.load("rose1_dvc", "train")
folder = ds.paths.ROSE1 / "SVC" / "train"
g.RESTRICTED.mkdir(parents=True, exist_ok=True)
for idx in (0, 12):
    s, d = rs[idx], rd[idx]
    sid = s.sid.split("_")[-1]
    thick = ds._mask(folder / "thick_gt" / f"{sid}.tif")
    thin = s.centre
    k = 3
    pic = np.stack([up(grey(s.image), k)] * 3, axis=-1)
    lab = np.zeros((304, 304, 3), np.uint8)
    lab[thick] = (255, 255, 255)
    lab[thin & ~thick] = (255, 80, 80)
    lab[thin & thick] = (60, 120, 255)
    lab = np.stack([up(lab[..., i], k) for i in range(3)], axis=-1)
    dpic = np.stack([up(grey(d.image), k)] * 3, axis=-1)
    dl = rgb_overlay(d.image, d.centre, (255, 60, 60))
    dl = np.stack([up(dl[..., i], k) for i in range(3)], axis=-1)
    Image.fromarray(np.concatenate([np.concatenate([pic, lab], axis=1), np.concatenate([dpic, dl], axis=1)], axis=0)).save(g.RESTRICTED / f"look_rose1_train_{sid}.png")
    print("rose", sid, "svc mean %.3f sd %.3f levels %d" % (s.image.mean(), s.image.std(), len(np.unique(s.image))), "thick %.3f thin %.4f" % (thick.mean(), thin.mean()),
          "dvc mean %.3f sd %.3f" % (d.image.mean(), d.image.std()), "deep lines %.4f" % d.centre.mean())
