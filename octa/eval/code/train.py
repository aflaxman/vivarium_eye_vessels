"""Training, prediction, choice of the threshold and scoring: one code path for every experiment.

Training   random windows of `crop` pixels, batch 4; flips and quarter turns; gamma, blur, noise,
           gain and offset on the grey values; loss = cross-entropy + soft Dice over valid pixels;
           AdamW, linear warm-up and cosine decay; a fixed number of steps, no early stopping.
Grey values  an image is standardised (mean 0, SD 1) with the statistics of the whole image
           ("image") or of the window itself ("crop": for the 91 px regions of Giarratano, where
           the region is all the network ever sees). At test time the whole input is the window.
Threshold  the probability threshold is the one that maximises the mean primary score (Dice for
           mask labels, centre-line F1 for centre-line labels) on images that belong to the
           training side: the validation part, the simulated validation images, or, with few
           labels, the k training images themselves. Of thresholds within 0.002 of the best
           score the one nearest 0.5 is taken. Test labels are never used.
Seeds      one seed sets Python, NumPy and PyTorch; windows and augmentations come from a NumPy
           generator made from that seed, so a run is reproducible on the same machine and threads.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path

THREADS = min(2, max(1, int(os.environ.get("OCTA_EVAL_THREADS", "2"))))  # never more than two
os.environ.setdefault("OMP_NUM_THREADS", str(THREADS))
os.environ.setdefault("MKL_NUM_THREADS", str(THREADS))

import numpy as np
import torch
import torch.nn.functional as F
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
from datasets import Info, Sample  # noqa: E402

torch.set_num_threads(THREADS)
try:
    torch.set_num_interop_threads(1)
except RuntimeError:
    pass

THRESHOLDS = [round(0.05 * i, 2) for i in range(1, 20)]
THRESHOLD_TIE = 0.002
BATCH = 4


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed % (2**32))
    torch.manual_seed(seed)


@dataclass
class Item:
    image: np.ndarray  # float32, [0, 1]
    target: np.ndarray  # float32, 0 or 1
    valid: np.ndarray  # float32, 0 or 1
    mean: float
    std: float


def image_stats(image: np.ndarray, valid: np.ndarray | None) -> tuple[float, float]:
    v = image[valid] if valid is not None else image
    return float(v.mean()), float(v.std()) + 1e-6


def make_items(samples: list[Sample]) -> list[Item]:
    out = []
    for s in samples:
        valid = np.ones(s.image.shape, bool) if s.valid is None else s.valid
        m, sd = image_stats(s.image, valid)
        out.append(Item(s.image.astype(np.float32), s.target.astype(np.float32), valid.astype(np.float32), m, sd))
    return out


def _window(rng: np.random.Generator, item: Item, crop: int, norm_scope: str, augment: bool) -> tuple[np.ndarray, ...]:
    h, w = item.image.shape
    if h < crop or w < crop:
        raise ValueError(f"image {h} x {w} is smaller than the window {crop}")
    y0 = int(rng.integers(0, h - crop + 1))
    x0 = int(rng.integers(0, w - crop + 1))
    sl = (slice(y0, y0 + crop), slice(x0, x0 + crop))
    x, y, v = item.image[sl], item.target[sl], item.valid[sl]
    mean, std = item.mean, item.std
    if norm_scope == "crop":
        mean, std = image_stats(x, v > 0)
    if augment:
        k = int(rng.integers(0, 4))
        flip = bool(rng.integers(0, 2))
        x, y, v = (np.rot90(a, k) for a in (x, y, v))
        if flip:
            x, y, v = (np.fliplr(a) for a in (x, y, v))
        if rng.random() < 0.5:  # gamma, on the grey values in [0, 1]
            g = float(np.exp(rng.uniform(-0.35, 0.35)))
            x = np.power(np.clip(x, 0.0, 1.0), g)
            mean, std = (mean**g, std * g * max(mean, 1e-3) ** (g - 1.0)) if norm_scope == "image" else image_stats(x, v > 0)
        if rng.random() < 0.2:
            x = ndi.gaussian_filter(x, float(rng.uniform(0.3, 0.8)))
        if rng.random() < 0.5:
            x = x + rng.normal(0.0, float(rng.uniform(0.0, 0.08)), x.shape).astype(np.float32)
    x = (x - mean) / std
    if augment:
        x = x * float(np.exp(rng.uniform(-0.25, 0.25))) + float(rng.uniform(-0.25, 0.25))
    x = np.where(v > 0, x, 0.0)
    return (np.ascontiguousarray(x, np.float32), np.ascontiguousarray(y, np.float32), np.ascontiguousarray(v, np.float32))


def batch(rng: np.random.Generator, items: list[Item], crop: int, norm_scope: str, augment: bool = True):
    xs, ys, vs = [], [], []
    for _ in range(BATCH):
        x, y, v = _window(rng, items[int(rng.integers(0, len(items)))], crop, norm_scope, augment)
        xs.append(x), ys.append(y), vs.append(v)
    to = lambda a: torch.from_numpy(np.stack(a)[:, None]).contiguous(memory_format=torch.channels_last)  # noqa: E731
    return to(xs), to(ys), to(vs)


def loss_fn(logits: torch.Tensor, y: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
    bce = (F.binary_cross_entropy_with_logits(logits, y, reduction="none") * v).sum() / v.sum().clamp(min=1.0)
    p = torch.sigmoid(logits) * v
    inter = (p * y).sum()
    soft_dice = 1.0 - (2.0 * inter + 1.0) / (p.sum() + (y * v).sum() + 1.0)
    return bce + soft_dice


def fit(
    model: torch.nn.Module,
    items: list[Item],
    steps: int,
    crop: int,
    norm_scope: str,
    lr: float,
    seed: int,
    weight_decay: float = 1e-4,
    hook=None,
    hook_every: int = 0,
) -> dict:
    """Train `model` in place for `steps` steps; returns the time and the loss at the end."""
    set_seed(seed)
    rng = np.random.default_rng(seed)
    model.train().to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    warm = max(1, int(0.05 * steps))

    def rate(step: int) -> float:
        if step < warm:
            return (step + 1) / warm
        t = (step - warm) / max(1, steps - warm)
        return 0.01 + 0.99 * 0.5 * (1.0 + np.cos(np.pi * t))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, rate)
    t0 = time.perf_counter()
    losses, curve = [], []
    for step in range(steps):
        x, y, v = batch(rng, items, crop, norm_scope)
        opt.zero_grad(set_to_none=True)
        loss = loss_fn(models.forward_padded(model, x), y, v)
        loss.backward()
        opt.step()
        sched.step()
        losses.append(loss.item())
        if hook is not None and hook_every and ((step + 1) % hook_every == 0 or step + 1 == steps):
            t_hook = time.perf_counter()
            curve.append({"step": step + 1, "train_time_s": t_hook - t0, **hook(model)})
            model.train()
            t0 += time.perf_counter() - t_hook  # the clock counts training only
    return {
        "train_time_s": time.perf_counter() - t0,
        "steps": steps,
        "loss_first": float(np.mean(losses[:20])),
        "loss_last": float(np.mean(losses[-50:])),
        "curve": curve,
    }


@torch.no_grad()
def predict(model: torch.nn.Module, samples: list[Sample]) -> list[np.ndarray]:
    """Vessel probability of every pixel, image by image (the whole image is the window)."""
    model.eval()
    out = []
    for s in samples:
        mean, std = image_stats(s.image, s.valid)
        x = (s.image.astype(np.float32) - mean) / std
        if s.valid is not None:
            x = np.where(s.valid, x, 0.0).astype(np.float32)
        t = torch.from_numpy(x[None, None]).contiguous(memory_format=torch.channels_last)
        out.append(torch.sigmoid(models.forward_padded(model, t))[0, 0].numpy().copy())
    return out


def primary_key(info: Info) -> str:
    return "dice" if info.label_kind == "mask" else "cl_f1"


def choose_threshold(probs: list[np.ndarray], samples: list[Sample], info: Info) -> tuple[float, float]:
    """The threshold with the highest mean primary score on these (training-side) images.

    Where several thresholds come within THRESHOLD_TIE of the best score (a network that has seen
    the images scores alike over a wide range), the one nearest 0.5 is taken, the higher on a draw.
    """
    scores = []
    for thr in THRESHOLDS:
        vals = []
        for p, s in zip(probs, samples):
            pred = p >= thr
            if s.valid is not None:
                pred = pred & s.valid
            if info.label_kind == "mask":
                target = s.target if s.valid is None else s.target & s.valid
                vals.append(metrics.dice(pred, target))
            else:
                centre = s.centre if s.valid is None else s.centre & s.valid
                vals.append(metrics.centreline_detection(metrics.skeleton(pred), centre)["cl_f1"])
        scores.append(float(np.mean(vals)))
    top = max(scores)
    near = [(abs(t - 0.5), -t, t, s) for t, s in zip(THRESHOLDS, scores) if s >= top - THRESHOLD_TIE]
    _, _, thr, score = min(near)
    return thr, score


def evaluate(probs: list[np.ndarray], samples: list[Sample], thr: float, info: Info) -> list[dict]:
    rows = []
    for p, s in zip(probs, samples):
        row = metrics.score(p >= thr, s.target, s.centre, s.valid, partial_label=(info.name == "rose1_dvc"))
        rows.append({"sid": s.sid, **row})
    return rows


def summary(rows: list[dict]) -> dict:
    return metrics.summarise([{k: v for k, v in r.items() if k != "sid"} for r in rows])


def record_path(name: str) -> Path:
    """Records of the development mode ("dev__...") lie in runs_dev/, every other record in runs/."""
    return (paths.RUNS_DEV if name.startswith(paths.DEV_PREFIX) else paths.RUNS) / f"{name}.json"


def have(name: str) -> bool:
    return record_path(name).exists()


def save_record(name: str, record: dict) -> None:
    record = {**record, "name": name, "written": time.strftime("%Y-%m-%d %H:%M:%S")}
    tmp = record_path(name).with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=1))
    tmp.replace(record_path(name))


def load_record(name: str) -> dict:
    return json.loads(record_path(name).read_text())


def run_and_score(
    name: str,
    info: Info,
    net: str,
    train_samples: list[Sample],
    select_samples: list[Sample],
    test_samples: list[Sample],
    steps: int,
    lr: float,
    seed: int,
    extra: dict,
    init_weights: Path | None = None,
    save_weights: Path | None = None,
    curve_every: int = 0,
) -> dict:
    """Train one network, choose its threshold on `select_samples`, score it on the test images."""
    set_seed(seed)
    model = models.build(net)
    if init_weights is not None:
        model.load_state_dict(torch.load(init_weights, map_location="cpu", weights_only=True))
    items = make_items(train_samples)

    def hook(m: torch.nn.Module) -> dict:
        pr = predict(m, select_samples)
        thr, val = choose_threshold(pr, select_samples, info)
        return {"select_threshold": thr, "select_score": val}

    fitted = fit(model, items, steps, info.crop, info.norm_scope, lr, seed, hook=hook if curve_every else None, hook_every=curve_every)
    t0 = time.perf_counter()
    thr, select_score = choose_threshold(predict(model, select_samples), select_samples, info)
    rows = evaluate(predict(model, test_samples), test_samples, thr, info)
    eval_time = time.perf_counter() - t0
    if save_weights is not None:
        save_weights.parent.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), save_weights)
    record = {
        "name": name,
        "test_set": info.name,
        "table": info.table,
        "net": net,
        "parameters": models.count_parameters(model),
        "n_train": len(train_samples),
        "n_select": len(select_samples),
        "n_test": len(test_samples),
        "steps": steps,
        "batch": BATCH,
        "crop": info.crop,
        "lr": lr,
        "seed": seed,
        "threshold": thr,
        "select_score": select_score,
        "primary": primary_key(info),
        "eval_time_s": eval_time,
        "load_average": os.getloadavg()[0],
        "threads": torch.get_num_threads(),
        **fitted,
        **extra,
        "summary": summary(rows),
        "per_image": rows,
    }
    save_record(name, record)
    return record
