"""Readers, the network and the scores of this verification, written for it.

Nothing here imports the harness's loaders, metrics or training code, the colleague's tlib.py or the earlier
verifier's vlib.py. The one thing taken from the harness is the definition of the network (eval/code/models.py: the
layout of the saved weights), imported in net() and nowhere else.

Real images: DEVELOPMENT parts only, typed from the task and from section 2 of the protocol. This file has no path
to the test folder of ROSE-1 and holds no test identifier of Giarratano or OCTA-500 as something to open
(TEST_IDS exists only so that a record can be shown to name none of them). ROSE files are read as numbers; no
function here writes anything of them.

Scores, from the protocol's definitions, by other means than the harness's code where a means exists:
  centre-line detection   nearest-neighbour distances between the two sets of centre-line pixels from a k-d tree
                          (the harness: distance transforms; the earlier verifier: dilation with a disc)
  labelled zone           the convex hull of the corners of the labelled pixels from scipy.spatial.ConvexHull and
                          a half-plane test of every pixel centre, grown by a disc of 3 px
                          (the harness: skimage.convex_hull_image and a distance transform)
The skeleton is skimage's `skeletonize`, as in the protocol: a centre-line score is defined through it.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
RUNS_DEV = OCTA / "eval" / "runs_dev"
WEIGHTS = OCTA / "eval" / "weights"
SETS = OCTA / "round2" / "judging" / "sets"
T = OCTA / "round2" / "judging" / "transfer"
V = T / "verify"
OUT = V / "out"

DEV_PARTS = {
    "giarratano": (list(range(1, 22)), list(range(22, 31))),
    "rose1_svc": (list(range(1, 26)), list(range(26, 31))),
    "rose1_dvc": (list(range(1, 26)), list(range(26, 31))),
    "octa500_3m": (list(range(10301, 10441)), list(range(10441, 10451))),
}
TEST_IDS = {"giarratano": [str(i) for i in range(31, 56)], "octa500_3m": [str(i) for i in range(10451, 10501)]}
POLICY = {"giarratano": "all", "octa500_3m": "large", "rose1_svc": "thick_thin", "rose1_dvc": "thin"}
FOLDERS_OF_POLICY = {"all": ["all"], "large": ["large"], "thick_thin": ["thick", "thin"], "thin": ["thin"]}
PRIMARY = {"octa500_3m": "dice", "rose1_svc": "dice", "giarratano": "dice", "rose1_dvc": "cl_f1"}
GRID = [round(0.05 * i, 2) for i in range(1, 20)]
TIE = 0.002
ICON_ROWS, ICON_COLS = (272, 298), (6, 23)  # the slab icon of ROSE-1 with a margin of one pixel (protocol, section 2)
SQUARE3 = np.ones((3, 3), bool)


def dev_sid(test: str, i: int) -> str:
    """The identifier a record carries for a development image."""
    return f"train_{i:02d}" if test.startswith("rose1") else str(i)


def dev_ids(test: str) -> dict[str, list[str]]:
    tr, va = DEV_PARTS[test]
    return {"train": [dev_sid(test, i) for i in tr], "val": [dev_sid(test, i) for i in va]}


def read8(path: Path) -> np.ndarray:
    """A single-channel file as it is stored: uint8 (0 to 255) or bool. Every file of the real sets and of the simulated sets is one of the two."""
    im = Image.open(path)
    if im.mode not in ("L", "1"):
        raise ValueError(f"{path}: mode {im.mode}, expected a single 8-bit or 1-bit channel")
    return np.array(im)


def as_grey(a: np.ndarray) -> np.ndarray:
    return a.astype(np.float32) if a.dtype == bool else a.astype(np.float32) / np.float32(255.0)


def as_mask(a: np.ndarray) -> np.ndarray:
    return a.copy() if a.dtype == bool else a >= 128


def grow3(mask: np.ndarray) -> np.ndarray:
    """A mask grown by one pixel in all eight directions (what the harness trains and scores ROSE-1 deep lines as)."""
    p = np.pad(mask, 1)
    out = np.zeros(mask.shape, bool)
    for dy in range(3):
        for dx in range(3):
            out |= p[dy:dy + mask.shape[0], dx:dx + mask.shape[1]]
    return out


class Pic:
    __slots__ = ("sid", "part", "image", "target", "centre", "valid")

    def __init__(self, sid, part, image, target, centre, valid):
        self.sid, self.part, self.image, self.target, self.centre, self.valid = sid, part, image, target, centre, valid


def real_dev(test: str) -> list[Pic]:
    """The real development part of a test: its training part, then its validation part."""
    out = []
    tr, va = DEV_PARTS[test]
    for part, numbers in (("train", tr), ("val", va)):
        for i in numbers:
            if test == "giarratano":
                root = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
                image = as_grey(read8(root / "original_images" / f"{i}.tif"))
                target = as_mask(read8(root / "segmented_images" / f"{i}.png"))
                centre, valid = None, np.ones(image.shape, bool)
            elif test == "octa500_3m":
                root = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
                sub = "train" if i <= 10440 else "val"  # the copy's own folders for these numbers; no other folder is named here
                image = as_grey(read8(root / sub / "image" / f"{i}.bmp"))
                target = as_mask(read8(root / sub / "label" / f"{i}.bmp"))
                centre, valid = None, np.ones(image.shape, bool)
            else:
                slab = {"rose1_svc": "SVC", "rose1_dvc": "DVC"}[test]
                folder = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1" / slab / "train"
                image = as_grey(read8(folder / "img" / f"{i:02d}.tif"))
                valid = np.ones(image.shape, bool)
                valid[ICON_ROWS[0]:ICON_ROWS[1], ICON_COLS[0]:ICON_COLS[1]] = False
                gt = as_mask(read8(folder / "gt" / f"{i:02d}.tif"))
                if slab == "DVC":
                    centre, target = gt, grow3(gt)
                else:
                    centre, target = as_mask(read8(folder / "thin_gt" / f"{i:02d}.tif")), gt
            out.append(Pic(dev_sid(test, i), part, image, target, centre, valid))
    return out


# ---------------------------------------------------------------------------------------------- simulated sets

def sim_names(folder: Path) -> list[str]:
    return sorted(p.name[:-4] for p in (Path(folder) / "images").iterdir() if p.name.endswith(".png"))


def sim_split(folder: Path) -> tuple[list[str], list[str]]:
    """Training names and validation names: the last tenth of the sorted names (at least one) gives the threshold."""
    names = sim_names(folder)
    k = max(1, len(names) // 10)
    return names[:-k], names[-k:]


def sim_label(path: Path) -> np.ndarray:
    a = read8(path)
    return a.copy() if a.dtype == bool else a > 127


def sim_pics(folder: Path, policy: str, names: list[str]) -> list[Pic]:
    folder = Path(folder)
    out = []
    for n in names:
        image = as_grey(read8(folder / "images" / f"{n}.png"))
        centre = None
        if policy == "thick_thin":
            centre = sim_label(folder / "labels" / "thin" / f"{n}.png")
            target = sim_label(folder / "labels" / "thick" / f"{n}.png") | centre
        elif policy == "thin":
            centre = sim_label(folder / "labels" / "thin" / f"{n}.png")
            target = grow3(centre)
        else:
            target = sim_label(folder / "labels" / policy / f"{n}.png")
        out.append(Pic(n, "sim", image, target, centre, np.ones(image.shape, bool)))
    return out


def set_fingerprint(folder: Path, policy: str) -> str:
    """The md5 sum a record carries, by the recipe of the harness's description (simset.fingerprint's docstring)."""
    folder = Path(folder)
    meta = json.loads((folder / "meta.json").read_text())
    h = hashlib.md5(json.dumps([meta["pixel_size_um"], meta["device"], meta["slab"], meta.get("role", "simulator")]).encode())
    for sub in ["images"] + ["labels/" + s for s in FOLDERS_OF_POLICY[policy]]:
        for name in sorted(p.name for p in (folder / sub).iterdir() if p.name.endswith(".png")):
            h.update(f"{sub}/{name}".encode())
            h.update((folder / sub / name).read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------- the network

_MODELS = None


def net(weights: Path, channels_last: bool = True):
    """The U-Net of a weights file. `channels_last`: in the memory format in which the harness scored it after training."""
    global _MODELS
    import torch

    if _MODELS is None:
        sys.path.insert(0, str(OCTA / "eval" / "code"))
        import models as _m

        _MODELS = _m
    torch.set_num_threads(1)
    model = _MODELS.build("unet")
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model.eval()
    if channels_last:
        model = model.to(memory_format=torch.channels_last)
    return model


def logit_map(model, pic: Pic, channels_last: bool = True) -> np.ndarray:
    """The network's output before the sigmoid: the picture standardised with the mean and SD of its valid pixels,
    zero outside them, padded by reflection at the bottom and the right to a multiple of four, cut back."""
    import torch
    import torch.nn.functional as F

    v = pic.image[pic.valid]
    mean, sd = float(v.mean()), float(v.std()) + 1e-6
    x = (pic.image.astype(np.float32) - mean) / sd
    x = np.where(pic.valid, x, 0.0).astype(np.float32)
    t = torch.from_numpy(x[None, None])
    if channels_last:
        t = t.contiguous(memory_format=torch.channels_last)
    h, w = t.shape[-2:]
    ph, pw = (-h) % 4, (-w) % 4
    if ph or pw:
        t = F.pad(t, (0, pw, 0, ph), mode="reflect")
    with torch.no_grad():
        y = model(t)[..., :h, :w]
    return y[0, 0].numpy().copy()


def prob_of(z: np.ndarray) -> np.ndarray:
    import torch

    return torch.sigmoid(torch.from_numpy(z)).numpy()


def to_logit(q: float) -> float:
    return float(np.log(q) - np.log1p(-q))


def to_prob(z: float) -> float:
    return float(1.0 / (1.0 + np.exp(-z)))


# ---------------------------------------------------------------------------------------------- scores

def thin(mask: np.ndarray) -> np.ndarray:
    from skimage.morphology import skeletonize

    return skeletonize(mask) if mask.any() else np.zeros(mask.shape, bool)


def dice_of(pred: np.ndarray, label: np.ndarray) -> float:
    a, b = int(pred.sum()), int(label.sum())
    return 1.0 if a + b == 0 else 2.0 * int((pred & label).sum()) / (a + b)


def hmean(a: float, b: float) -> float:
    return 0.0 if a + b <= 0 else 2.0 * a * b / (a + b)


def line_match(sp: np.ndarray, sl: np.ndarray, tol: float) -> tuple[float, float, float, np.ndarray | None]:
    """Precision, recall and F1 of centre-line pixels matched within `tol` px, and for every pixel of sp (in the order
    of np.nonzero) whether it is matched. An empty set scores 1 against an empty set and 0 against a non-empty one."""
    from scipy.spatial import cKDTree

    n_p, n_l = int(sp.sum()), int(sl.sum())
    if n_p == 0 or n_l == 0:
        e = 1.0 if n_p == n_l else 0.0
        return e, e, e, None
    pp, pl = np.argwhere(sp).astype(float), np.argwhere(sl).astype(float)
    d_pl, _ = cKDTree(pl).query(pp)
    d_lp, _ = cKDTree(pp).query(pl)
    hit = d_pl <= tol + 1e-9
    prec, rec = float(hit.mean()), float((d_lp <= tol + 1e-9).mean())
    return prec, rec, hmean(prec, rec), hit


def hull_zone(sl: np.ndarray, tol: float = 3.0) -> np.ndarray:
    """The zone in which a partial label was drawn: the convex hull of the labelled pixels (their corners), every pixel
    whose centre lies in it, grown by `tol` px."""
    from scipy.spatial import ConvexHull

    if not sl.any():
        return np.zeros(sl.shape, bool)
    pts = np.argwhere(sl).astype(float)
    corners = np.concatenate([pts + o for o in ((-0.5, 0.0), (0.5, 0.0), (0.0, -0.5), (0.0, 0.5))])
    hull = ConvexHull(corners)
    yy, xx = np.mgrid[0:sl.shape[0], 0:sl.shape[1]]
    q = np.stack([yy.ravel(), xx.ravel()], 1).astype(float)
    inside = np.all(q @ hull.equations[:, :2].T + hull.equations[:, 2] <= 1e-10, axis=1).reshape(sl.shape)
    r = int(np.floor(tol))
    p = np.pad(inside, r)
    out = np.zeros(sl.shape, bool)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dy * dy + dx * dx <= tol * tol:
                out |= p[r + dy:r + dy + sl.shape[0], r + dx:r + dx + sl.shape[1]]
    return out


def all_scores(pred: np.ndarray, pic: Pic, deep: bool = False) -> dict:
    """The scores of the protocol for one image. Pixels outside `valid` leave marks, label and centre lines first."""
    v = pic.valid
    n = float(v.sum())
    pred = pred & v
    target = pic.target & v
    sp = thin(pred)
    sl = (pic.centre & v) if pic.centre is not None else thin(target)
    out = {"dice": dice_of(pred, target), "pred_fraction": float(pred.sum()) / n, "label_fraction": float(target.sum()) / n}
    n_sp, n_sl = int(sp.sum()), int(sl.sum())
    if n_sp == 0 and n_sl == 0:
        out["cldice"], out["cl_tprec"], out["cl_tsens"] = 1.0, 1.0, 1.0
    else:
        tp = float((sp & target).sum()) / n_sp if n_sp else 0.0
        ts = float((sl & pred).sum()) / n_sl if n_sl else 0.0
        out["cldice"], out["cl_tprec"], out["cl_tsens"] = hmean(tp, ts), tp, ts
    out["cl_precision"], out["cl_recall"], out["cl_f1"], hit = line_match(sp, sl, 3.0)
    out["cl_precision_t1"], out["cl_recall_t1"], out["cl_f1_t1"], _ = line_match(sp, sl, 1.0)
    if pic.centre is not None:
        c = pic.centre & v
        d = np.zeros(c.shape, bool)  # the label grown by a 3 x 3 cross
        d |= c
        d[1:] |= c[:-1]
        d[:-1] |= c[1:]
        d[:, 1:] |= c[:, :-1]
        d[:, :-1] |= c[:, 1:]
        tp_, fp_, fn_ = int((pred & d).sum()), int((pred & ~d).sum()), int((~pred & c).sum())
        out["dice_rose_tol"] = 1.0 if 2 * tp_ + fp_ + fn_ == 0 else 2.0 * tp_ / (2.0 * tp_ + fp_ + fn_)
        out["centre_fraction"] = float(c.sum()) / n
    if deep:
        zone = hull_zone(sl, 3.0)
        out["zone_fraction"] = float(zone.mean())
        out["zone_pred_fraction"] = float((pred & zone).sum()) / max(float(zone.sum()), 1.0)
        if hit is None:
            e = 1.0 if n_sp == n_sl else 0.0
            out["zone_cl_precision"], out["zone_cl_f1"] = e, e
        else:
            inz = zone[sp]
            zp = float(hit[inz].mean()) if inz.any() else 0.0
            out["zone_cl_precision"], out["zone_cl_f1"] = zp, hmean(zp, out["cl_recall"])
        out["share_of_marks_in_zone"] = float((pred & zone).sum()) / float(pred.sum()) if pred.any() else float("nan")
    return out


def pick_threshold(probs: list[np.ndarray], pics: list[Pic], primary: str) -> tuple[float, float, list[float]]:
    """The protocol's rule: the threshold of the grid with the best mean primary score on these pictures; of the
    thresholds within 0.002 of the best the one nearest 0.5, the higher on a draw."""
    scores = []
    for t in GRID:
        vals = []
        for p, pic in zip(probs, pics):
            pred = (p >= t) & pic.valid
            if primary == "dice":
                vals.append(dice_of(pred, pic.target & pic.valid))
            else:
                vals.append(line_match(thin(pred), pic.centre & pic.valid, 3.0)[2])
        scores.append(float(np.mean(vals)))
    top = max(scores)
    cands = [(abs(t - 0.5), -t, t, s) for t, s in zip(GRID, scores) if s >= top - TIE]
    _, _, t, s = min(cands)
    return t, s, scores
