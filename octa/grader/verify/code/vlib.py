"""Verification, stage 3: loaders, a U-Net in numpy and scores, all written here.

Nothing of the colleagues' folders and nothing of the harness is imported; no PyTorch is loaded.
Real pictures are opened by explicit identifiers of the training and validation parts only:
a path of a test part cannot be built by these functions.
"""
from __future__ import annotations

import pickle
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

N = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
OCTA = N / "octa"
VERIFY = OCTA / "grader" / "verify"
OUT = VERIFY / "out"
SETS = OCTA / "grader" / "sets"
R2SETS = OCTA / "round2" / "judging" / "sets"
WEIGHTS = OCTA / "eval" / "weights"
RUNS_DEV = OCTA / "eval" / "runs_dev"
UM = 3000.0 / 304.0

PARTS = {
    "giarratano": {"train": [str(i) for i in range(1, 22)], "val": [str(i) for i in range(22, 31)]},
    "rose1": {"train": [f"{i:02d}" for i in range(1, 26)], "val": [f"{i:02d}" for i in range(26, 31)]},
    "octa500_3m": {"train": [str(i) for i in range(10301, 10441)], "val": [str(i) for i in range(10441, 10451)]},
}
ICON = (slice(272, 298), slice(6, 23))  # the slab icon of the instrument in every ROSE-1 picture


def grey(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P", "RGB", "CMYK"):
        im = im.convert("L")
    a = np.asarray(im)
    if a.dtype == bool:
        return a.astype(np.float32)
    if a.dtype == np.uint16:
        return a.astype(np.float32) / 65535.0
    return a.astype(np.float32) / 255.0


def mask(path: Path) -> np.ndarray:
    return grey(path) > 0.5


def _ids(name: str, part: str) -> list[str]:
    if part not in ("train", "val"):
        raise ValueError("only the training and the validation part are opened here")
    return PARTS[name][part]


def giarratano(part: str) -> list[dict]:
    root = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
    out = []
    for sid in _ids("giarratano", part):
        out.append(dict(sid=sid, part=part, image=grey(root / "original_images" / f"{sid}.tif"),
                        target=mask(root / "segmented_images" / f"{sid}.png"), valid=None, centre=None))
    return out


def rose1(slab: str, part: str) -> list[dict]:
    """slab 'SVC' or 'DVC'; the train folder only (scans 01 to 25 are the training part, 26 to 30 the validation part)."""
    folder = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1" / slab / "train"
    out = []
    for sid in _ids("rose1", part):
        image = grey(folder / "img" / f"{sid}.tif")
        valid = np.ones(image.shape, bool)
        valid[ICON] = False
        gt = mask(folder / "gt" / f"{sid}.tif")
        d = dict(sid=sid, part=part, image=image, valid=valid)
        if slab == "DVC":
            d.update(centre=gt, target=ndi.binary_dilation(gt, structure=np.ones((3, 3), bool)))
        else:
            d.update(centre=mask(folder / "thin_gt" / f"{sid}.tif"), target=gt, thick=mask(folder / "thick_gt" / f"{sid}.tif"))
        out.append(d)
    return out


def octa500(part: str, every: int = 1) -> list[dict]:
    root = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
    out = []
    for sid in _ids("octa500_3m", part)[::every]:
        assert 10301 <= int(sid) <= 10450
        found = [p for p in (root / s / "image" / f"{sid}.bmp" for s in ("train", "val", "test")) if p.exists()]
        assert len(found) == 1, sid
        out.append(dict(sid=sid, part=part, image=grey(found[0]), target=mask(found[0].parent.parent / "label" / f"{sid}.bmp"),
                        valid=None, centre=None))
    return out


def dev(test: str) -> list[dict]:
    if test == "giarratano":
        return giarratano("train") + giarratano("val")
    if test == "rose1_svc":
        return rose1("SVC", "train") + rose1("SVC", "val")
    if test == "rose1_dvc":
        return rose1("DVC", "train") + rose1("DVC", "val")
    if test == "octa500_3m":
        return octa500("train") + octa500("val")
    raise ValueError(test)


# ----------------------------------------------------------------------------- weights without PyTorch


class _Storage:
    def __init__(self, dtype):
        self.dtype = dtype


_STORAGES = {"FloatStorage": np.float32, "DoubleStorage": np.float64, "LongStorage": np.int64, "IntStorage": np.int32,
             "HalfStorage": np.float16, "BoolStorage": np.bool_, "ByteStorage": np.uint8}


def _rebuild_tensor_v2(storage, offset, size, stride, *rest):
    arr = np.asarray(storage)
    n = int(np.prod(size)) if len(size) else 1
    flat = arr[offset:offset + n] if stride == tuple(int(np.prod(size[i + 1:])) for i in range(len(size))) else None
    if flat is None:
        flat = np.lib.stride_tricks.as_strided(arr[offset:], shape=size, strides=tuple(s * arr.itemsize for s in stride)).copy()
        return flat
    return flat.reshape(size).copy()


class _Unpickler(pickle.Unpickler):
    def __init__(self, file, zf, prefix):
        super().__init__(file)
        self.zf, self.prefix = zf, prefix

    def find_class(self, module, name):
        if module == "collections" and name == "OrderedDict":
            import collections

            return collections.OrderedDict
        if module == "torch._utils" and name == "_rebuild_tensor_v2":
            return _rebuild_tensor_v2
        if module == "torch" and name in _STORAGES:
            return _Storage(_STORAGES[name])
        raise pickle.UnpicklingError(f"refused: {module}.{name}")

    def persistent_load(self, pid):
        kind, storage, key, _location, _numel = pid
        assert kind == "storage"
        return np.frombuffer(self.zf.read(f"{self.prefix}/data/{key}"), dtype=storage.dtype)


def read_weights(path: Path) -> dict[str, np.ndarray]:
    """The state of a saved network as numpy arrays (a zip of a pickle and raw storages; only tensors are accepted)."""
    with zipfile.ZipFile(path) as zf:
        pkl = [n for n in zf.namelist() if n.endswith("/data.pkl")][0]
        prefix = pkl[: -len("/data.pkl")]
        import io

        return dict(_Unpickler(io.BytesIO(zf.read(pkl)), zf, prefix).load())


# ----------------------------------------------------------------------------- the small U-Net, in numpy


def conv3(x: np.ndarray, w: np.ndarray) -> np.ndarray:
    c, h, wd = x.shape
    xp = np.zeros((c, h + 2, wd + 2), np.float32)
    xp[:, 1:-1, 1:-1] = x
    out = np.zeros((w.shape[0], h * wd), np.float32)
    for i in range(3):
        for j in range(3):
            out += w[:, :, i, j] @ np.ascontiguousarray(xp[:, i:i + h, j:j + wd]).reshape(c, -1)
    return out.reshape(w.shape[0], h, wd)


def group_norm(x: np.ndarray, weight: np.ndarray, bias: np.ndarray, groups: int = 4, eps: float = 1e-5) -> np.ndarray:
    c, h, w = x.shape
    g = x.reshape(groups, -1).astype(np.float64)
    mean = g.mean(axis=1, keepdims=True)
    var = g.var(axis=1, keepdims=True)
    y = ((g - mean) / np.sqrt(var + eps)).reshape(c, h, w)
    return (y * weight[:, None, None] + bias[:, None, None]).astype(np.float32)


def double_conv(x: np.ndarray, sd: dict, name: str) -> np.ndarray:
    for k in (0, 3):
        x = conv3(x, sd[f"{name}.{k}.weight"])
        x = group_norm(x, sd[f"{name}.{k + 1}.weight"], sd[f"{name}.{k + 1}.bias"])
        np.maximum(x, 0.0, out=x)
    return x


def max_pool2(x: np.ndarray) -> np.ndarray:
    c, h, w = x.shape
    return x[:, : h // 2 * 2, : w // 2 * 2].reshape(c, h // 2, 2, w // 2, 2).max(axis=(2, 4))


def _axis_weights(n_in: int, n_out: int):
    src = (np.arange(n_out) + 0.5) * (n_in / n_out) - 0.5
    src = np.clip(src, 0.0, None)
    i0 = np.minimum(np.floor(src).astype(int), n_in - 1)
    i1 = np.minimum(i0 + 1, n_in - 1)
    return i0, i1, (src - i0).astype(np.float32)


def bilinear(x: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """F.interpolate(mode='bilinear', align_corners=False)."""
    i0, i1, fy = _axis_weights(x.shape[1], size[0])
    x = x[:, i0, :] * (1.0 - fy)[None, :, None] + x[:, i1, :] * fy[None, :, None]
    j0, j1, fx = _axis_weights(x.shape[2], size[1])
    return x[:, :, j0] * (1.0 - fx)[None, None, :] + x[:, :, j1] * fx[None, None, :]


def unet_logits(sd: dict, x: np.ndarray) -> np.ndarray:
    h, w = x.shape
    ph, pw = (-h) % 4, (-w) % 4
    if ph or pw:
        x = np.pad(x, ((0, ph), (0, pw)), mode="reflect")
    x = x[None].astype(np.float32)
    e0 = double_conv(x, sd, "enc0")
    e1 = double_conv(max_pool2(e0), sd, "enc1")
    b = double_conv(max_pool2(e1), sd, "bottom")
    d1 = double_conv(np.concatenate([bilinear(b, e1.shape[-2:]), e1], 0), sd, "dec1")
    d0 = double_conv(np.concatenate([bilinear(d1, e0.shape[-2:]), e0], 0), sd, "dec0")
    y = np.tensordot(sd["head.weight"][:, :, 0, 0], d0, axes=([1], [0]))[0] + sd["head.bias"][0]
    return y[:h, :w]


def predict(sd: dict, sample: dict) -> np.ndarray:
    """Vessel probability per pixel; the whole picture standardised by its own (valid) mean and SD, as the harness does."""
    image, valid = sample["image"].astype(np.float32), sample["valid"]
    v = image[valid] if valid is not None else image
    mean, std = float(v.mean()), float(v.std()) + 1e-6
    x = (image - mean) / std
    if valid is not None:
        x = np.where(valid, x, 0.0).astype(np.float32)
    z = unet_logits(sd, x).astype(np.float64)
    return 1.0 / (1.0 + np.exp(-np.clip(z, -60, 60)))


# ----------------------------------------------------------------------------- scores, written here


def dice(a: np.ndarray, b: np.ndarray) -> float:
    s = int(a.sum()) + int(b.sum())
    return 2.0 * int((a & b).sum()) / s if s else 1.0


def cl_scores(pred: np.ndarray, centre: np.ndarray, tol: float = 3.0) -> dict:
    """Centre lines of the prediction (its skeleton) against hand-drawn centre lines, within tol px (a circle)."""
    sp = skeletonize(pred) if pred.any() else np.zeros(pred.shape, bool)
    n_p, n_l = int(sp.sum()), int(centre.sum())
    if n_p == 0 or n_l == 0:
        e = 1.0 if n_p == n_l else 0.0
        return dict(cl_precision=e, cl_recall=e, cl_f1=e)
    prec = float((ndi.distance_transform_edt(~centre)[sp] <= tol).mean())
    rec = float((ndi.distance_transform_edt(~sp)[centre] <= tol).mean())
    return dict(cl_precision=prec, cl_recall=rec, cl_f1=2 * prec * rec / (prec + rec) if prec + rec else 0.0)


def skeleton_stats(m: np.ndarray, valid: np.ndarray | None = None) -> dict:
    """Marked fraction, length of skeleton per area (mm/mm2; a skeleton pixel counts one pixel of length), mean stroke (area / length)."""
    n = float(valid.sum()) if valid is not None else float(m.size)
    if valid is not None:
        m = m & valid
    sk = skeletonize(m) if m.any() else np.zeros(m.shape, bool)
    length_px = float(sk.sum())
    return dict(fraction=float(m.sum()) / n, skeleton_mm_per_mm2=length_px * UM / (n * UM * UM) * 1000.0,
                stroke_px=float(m.sum()) / length_px if length_px else float("nan"))
