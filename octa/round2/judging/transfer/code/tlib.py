"""Readers and scores of the pre-training test of round 2: a COPY of the verifier's pilot/verify/vlib.py
(checksum of the original in out/state_before/verifier_scripts.sha256), with the folders of this task (SETS, V,
OUT) in place of the verifier's and nothing else changed. The verifier's description follows.

Own readers and scores of the verification. Nothing here imports the harness's loaders, metrics or training code.

The one thing taken from the harness is the definition of the network (eval/code/models.py: the layout of the
saved weights); it is imported by net() and nowhere else.

Splits: typed from section 2 of the protocol, DEVELOPMENT parts only. This file has no path to a test folder
of ROSE-1 and no test identifier of Giarratano or OCTA-500; `real_dev()` cannot return a test image.
ROSE files are read as numbers and nothing of them is written by any function here.
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import convex_hull_image, skeletonize

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
SETS = OCTA / "round2" / "judging" / "sets"
RUNS_DEV = OCTA / "eval" / "runs_dev"
WEIGHTS = OCTA / "eval" / "weights"
V = OCTA / "round2" / "judging" / "transfer"
OUT = V / "out"

# development parts (training, validation) as the protocol's table of section 2 gives them
DEV = {
    "giarratano": {"train": [str(i) for i in range(1, 22)], "val": [str(i) for i in range(22, 31)]},
    "rose1_svc": {"train": [f"{i:02d}" for i in range(1, 26)], "val": [f"{i:02d}" for i in range(26, 31)]},
    "rose1_dvc": {"train": [f"{i:02d}" for i in range(1, 26)], "val": [f"{i:02d}" for i in range(26, 31)]},
    "octa500_3m": {"train": [str(i) for i in range(10301, 10441)], "val": [str(i) for i in range(10441, 10451)]},
}
TEST_IDS = {  # only to show that a record names none of them; never used to open a file
    "giarratano": [str(i) for i in range(31, 56)],
    "octa500_3m": [str(i) for i in range(10451, 10501)],
}
POLICY = {"giarratano": "all", "octa500_3m": "large", "rose1_svc": "thick_thin", "rose1_dvc": "thin"}
POLICY_FOLDERS = {"all": ["all"], "large": ["large"], "thick_thin": ["thick", "thin"], "thin": ["thin"]}
PRIMARY = {"octa500_3m": "dice", "rose1_svc": "dice", "giarratano": "dice", "rose1_dvc": "cl_f1"}
GRID = [round(0.05 * i, 2) for i in range(1, 20)]  # the harness's grid of thresholds, 0.05 to 0.95
TIE = 0.002


@dataclass
class S:
    sid: str
    part: str
    image: np.ndarray  # float32 in [0, 1]
    target: np.ndarray  # bool: what Dice is taken against
    centre: np.ndarray | None  # bool: hand-drawn centre lines, where the set has them
    valid: np.ndarray  # bool
    thick: np.ndarray | None = None  # ROSE-1 superficial: thick_gt


def grey(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode not in ("L", "I;16", "1", "F", "I"):
        im = im.convert("L")
    a = np.asarray(im)
    if a.dtype == bool:
        return a.astype(np.float32)
    if a.dtype == np.uint16:
        return a.astype(np.float32) / 65535.0
    return a.astype(np.float32) / 255.0


def real_dev(test: str) -> list[S]:
    """The real development part of a test (training part first, then validation part)."""
    out = []
    for part in ("train", "val"):
        for i in DEV[test][part]:
            if test == "giarratano":
                root = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
                image = grey(root / "original_images" / f"{i}.tif")
                target = grey(root / "segmented_images" / f"{i}.png") > 0.5
                out.append(S(i, part, image, target, None, np.ones(image.shape, bool)))
            elif test == "octa500_3m":
                root = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
                found = [p for p in (root / s / "image" / f"{i}.bmp" for s in ("train", "val", "test")) if p.exists()]  # the copy's own folders; the split is by number
                assert len(found) == 1, (i, found)
                image = grey(found[0])
                target = grey(found[0].parent.parent / "label" / f"{i}.bmp") > 0.5
                out.append(S(i, part, image, target, None, np.ones(image.shape, bool)))
            else:
                slab = {"rose1_svc": "SVC", "rose1_dvc": "DVC"}[test]
                folder = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1" / slab / "train"  # the train folder holds training and validation part
                image = grey(folder / "img" / f"{i}.tif")
                valid = np.ones(image.shape, bool)
                valid[272:298, 6:23] = False  # the slab icon with a margin of one (protocol, section 2)
                gt = grey(folder / "gt" / f"{i}.tif") > 0.5
                if slab == "DVC":
                    centre, target, thick = gt, ndi.binary_dilation(gt, structure=np.ones((3, 3), bool)), None
                else:
                    centre, target = grey(folder / "thin_gt" / f"{i}.tif") > 0.5, gt
                    thick = grey(folder / "thick_gt" / f"{i}.tif") > 0.5
                out.append(S(f"train_{i}", part, image, target, centre, valid, thick))
    return out


def sim_ids(folder: Path) -> list[str]:
    return sorted(p.stem for p in (folder / "images").glob("*.png"))


def sim_mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def sim_samples(folder: Path, policy: str, ids: list[str]) -> list[S]:
    """Pictures of a simulated set with the training target of one label policy (protocol, section 6)."""
    out = []
    for i in ids:
        image = np.asarray(Image.open(folder / "images" / f"{i}.png").convert("L")).astype(np.float32) / 255.0
        centre = None
        if policy == "thick_thin":
            centre = sim_mask(folder / "labels" / "thin" / f"{i}.png")
            target = sim_mask(folder / "labels" / "thick" / f"{i}.png") | centre
        elif policy == "thin":
            centre = sim_mask(folder / "labels" / "thin" / f"{i}.png")
            target = ndi.binary_dilation(centre, structure=np.ones((3, 3), bool))
        else:
            target = sim_mask(folder / "labels" / policy / f"{i}.png")
        out.append(S(i, "sim", image, target, centre, np.ones(image.shape, bool)))
    return out


def sim_split(folder: Path) -> tuple[list[str], list[str]]:
    """The first nine tenths of the sorted names are trained on, the last tenth gives the threshold."""
    ids = sim_ids(folder)
    n_val = max(1, len(ids) // 10)
    return ids[:-n_val], ids[-n_val:]


def fingerprint(folder: Path, policy: str) -> str:
    """The md5 that a record carries, by the recipe of the harness's description: the four entries of meta.json
    that enter a run, then name and bytes of every image and of every label file of the policy's folders."""
    meta = json.loads((folder / "meta.json").read_text())
    h = hashlib.md5(json.dumps([meta["pixel_size_um"], meta["device"], meta["slab"], meta.get("role", "simulator")]).encode())
    for sub in ["images"] + [f"labels/{s}" for s in POLICY_FOLDERS[policy]]:
        for p in sorted((folder / sub).glob("*.png")):
            h.update(f"{sub}/{p.name}".encode())
            h.update(p.read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------- the network

_MODELS = None


def net(weights: Path):
    global _MODELS
    import torch

    if _MODELS is None:
        sys.path.insert(0, str(OCTA / "eval" / "code"))
        import models as _m  # the layout of the weights; nothing else of the harness

        _MODELS = _m
    torch.set_num_threads(1)
    model = _MODELS.build("unet")
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model.eval()
    return model


def probability(model, s: S) -> np.ndarray:
    """Vessel probability of every pixel: the image standardised with the mean and SD of its valid pixels, zero
    outside them, padded by reflection to a multiple of four at the bottom and the right, cut back."""
    import torch
    import torch.nn.functional as F

    v = s.image[s.valid]
    x = (s.image.astype(np.float32) - float(v.mean())) / (float(v.std()) + 1e-6)
    x = np.where(s.valid, x, 0.0).astype(np.float32)
    t = torch.from_numpy(x[None, None])
    h, w = t.shape[-2:]
    ph, pw = (-h) % 4, (-w) % 4
    if ph or pw:
        t = F.pad(t, (0, pw, 0, ph), mode="reflect")
    with torch.no_grad():
        y = torch.sigmoid(model(t))[0, 0, :h, :w]
    return y.numpy().copy()


# ---------------------------------------------------------------------------------------------- scores

def disc(radius: float) -> np.ndarray:
    r = int(np.floor(radius))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (yy * yy + xx * xx) <= radius * radius


def within(mask: np.ndarray, radius: float) -> np.ndarray:
    """Pixels no farther than `radius` (Euclidean) from a pixel of the mask: by dilation with a disc."""
    if not mask.any():
        return np.zeros(mask.shape, bool)
    return ndi.binary_dilation(mask, structure=disc(radius))


def skel(mask: np.ndarray) -> np.ndarray:
    return skeletonize(mask.astype(bool)) if mask.any() else np.zeros(mask.shape, bool)


def ratio(num: float, den: float, empty: float = 1.0) -> float:
    return float(num / den) if den > 0 else empty


def dice(p: np.ndarray, l: np.ndarray) -> float:
    return ratio(2.0 * np.count_nonzero(p & l), np.count_nonzero(p) + np.count_nonzero(l))


def harmonic(a: float, b: float) -> float:
    return 2.0 * a * b / (a + b) if a + b > 0 else 0.0


def cl_detection(sp: np.ndarray, sl: np.ndarray, tol: float) -> tuple[float, float, float]:
    """(precision, recall, F1) of centre-line pixels matched within `tol` pixels."""
    n_p, n_l = np.count_nonzero(sp), np.count_nonzero(sl)
    if n_p == 0 or n_l == 0:
        e = 1.0 if n_p == n_l else 0.0
        return e, e, e
    prec = np.count_nonzero(sp & within(sl, tol)) / n_p
    rec = np.count_nonzero(sl & within(sp, tol)) / n_l
    return float(prec), float(rec), harmonic(prec, rec)


def scores(pred: np.ndarray, s: S, deep: bool = False) -> dict[str, float]:
    """The scores of the protocol's section 3 for one image, written from their definitions."""
    v = s.valid
    p = pred & v
    l = s.target & v
    n = float(np.count_nonzero(v))
    sp = skel(p)
    sl = (s.centre & v) if s.centre is not None else skel(l)
    out = {"dice": dice(p, l), "pred_fraction": np.count_nonzero(p) / n, "label_fraction": np.count_nonzero(l) / n}
    n_sp, n_sl = np.count_nonzero(sp), np.count_nonzero(sl)
    if n_sp == 0 and n_sl == 0:
        out["cldice"] = 1.0
    else:
        out["cldice"] = harmonic(ratio(np.count_nonzero(sp & l), n_sp, 0.0), ratio(np.count_nonzero(sl & p), n_sl, 0.0))
    out["cl_precision"], out["cl_recall"], out["cl_f1"] = cl_detection(sp, sl, 3.0)
    out["cl_precision_t1"], out["cl_recall_t1"], out["cl_f1_t1"] = cl_detection(sp, sl, 1.0)
    if deep:
        zone = within(convex_hull_image(sl), 3.0) if sl.any() else np.zeros(sl.shape, bool)
        inside = sp & zone
        if n_sp == 0 or n_sl == 0:
            zp = 1.0 if n_sp == n_sl else 0.0
            out["zone_cl_precision"], out["zone_cl_f1"] = zp, zp
        else:
            zp = np.count_nonzero(inside & within(sl, 3.0)) / np.count_nonzero(inside) if inside.any() else 0.0
            out["zone_cl_precision"], out["zone_cl_f1"] = float(zp), harmonic(zp, out["cl_recall"])
        cross = ndi.generate_binary_structure(2, 1)
        dil = ndi.binary_dilation(s.centre & v, structure=cross)
        tp, fp, fn = np.count_nonzero(p & dil), np.count_nonzero(p & ~dil), np.count_nonzero(~p & s.centre & v)
        out["dice_rose_tol"] = ratio(2.0 * tp, 2.0 * tp + fp + fn)
        out["zone_fraction"] = float(zone.mean())
        out["zone_pred_fraction"] = np.count_nonzero(p & zone) / max(1.0, float(np.count_nonzero(zone)))
    return {k: float(x) for k, x in out.items()}


def choose_threshold(probs: list[np.ndarray], samples: list[S], kind: str) -> tuple[float, float, list[float]]:
    """The threshold of the grid with the best mean primary score on these images; of those within 0.002 of the
    best the one nearest 0.5, the higher on a draw (protocol, section 4). Returns (threshold, score, all scores)."""
    means = []
    for t in GRID:
        vals = []
        for p, s in zip(probs, samples):
            pred = (p >= t) & s.valid
            if kind == "dice":
                vals.append(dice(pred, s.target & s.valid))
            else:
                vals.append(cl_detection(skel(pred), s.centre & s.valid, 3.0)[2])
        means.append(float(np.mean(vals)))
    top = max(means)
    near = sorted((abs(t - 0.5), -t, t, m) for t, m in zip(GRID, means) if m >= top - TIE)
    return near[0][2], near[0][3], means
