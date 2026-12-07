"""One training of experiment 3D-1 (protocol, 4.2, 4.3 and 12.6).

    train.py ARM SEED [--steps 2000] [--fields 6001,6002] [--scans 0,1] [--out DIR]

ARM is R, N, X, Z, H, R0 (the 3D network) or 2D-V, 2D-P (the 2D reference). The run is
written to ``runs/{arm}_s{seed}`` (``..._{steps}`` for a run of another length):
``weights.pt`` (the last weights), ``log.jsonl`` (the loss every 50 steps, seconds a
step) and ``record.json`` (settings, seeds, the files read with their digests, the loss
curve, the digest of the weights, and the lumen loss on the fixed set of 64 windows that
the word "trained out" is read from). ``--fields`` and ``--scans`` are for trials on a few
volumes; a run of the queue names neither.

A training reads its own training volumes and their truth, and nothing else: no
threshold field, no test eye (the process has the role ``train``).
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage

import data
import nets
import places

import torch  # noqa: E402  (after nets, which sets the threads and leaves the A11 line)
import torch.nn.functional as F  # noqa: E402

STEPS = 2000
WINDOW = {3: 64, 2: 96}
BATCH = {3: 2, 2: 4}
RATE, WEIGHT_DECAY = 2e-3, 1e-4
WARM_UP, LAST_RATE = 0.05, 0.01
WEIGHT_KIND, WEIGHT_TAIL = 0.5, 0.5
# Addendum 2, 1.3: the weight of each of the two projected answers of a 2D reference.
WEIGHT_PROJECTED = 0.5
PROJECTED = ("large", "capillary")
LOG_EVERY = 50
FIXED_WINDOWS, FIXED_SEED = 64, 99


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed % (2**32))
    torch.manual_seed(seed)


def run_name(arm: str, seed: int, steps: int = STEPS) -> str:
    return f"{arm}_s{seed}" + ("" if steps == STEPS else f"_{steps}")


def generator_seed(arm: str, seed: int, steps: int = STEPS) -> list[int]:
    """The seed of the generator of windows and changes (protocol, 12.6)."""
    number = places.ARMS[arm]["number"]
    return [number, seed] if steps == STEPS else [number, seed, steps]


@dataclass
class TrainingSet:
    """The volumes (or pictures) of an arm in memory, with what is taught on them."""

    arm: str
    dims: int
    inputs: list[np.ndarray] = field(default_factory=list)
    stats: list[tuple[float, float]] = field(default_factory=list)
    fields: list[int] = field(default_factory=list)
    tails: list[np.ndarray] = field(default_factory=list)
    targets: dict[int, dict[str, np.ndarray]] = field(default_factory=dict)
    files: list[dict[str, Any]] = field(default_factory=list)


def targets_3d(truth: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Per voxel: lumen (a class voxel), valid (not a class voxel that the scan could not
    show) and kind (0 artery, 1 vein, 2 capillary; -1 where there is no class voxel that
    the scan could show: addendum 1, A.15, point 6)."""
    klass = truth["klass"]
    kind = klass.astype(np.int8) - 1
    kind[~truth["shown"]] = -1
    return {"lumen": klass > 0, "valid": ~((klass > 0) & ~truth["shown"]), "kind": kind}


def targets_2d(truth: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Per pixel, from the 2D labels of the protocol's 3.6: lumen; kind 0 where the A-scan
    holds artery voxels of K only, 1 vein voxels only, 2 where it has the label
    ``capillary``, -1 elsewhere (no kind is taught by the softmax there); and the labels
    ``large`` and ``capillary`` themselves, which the two projected answers are held
    against at every pixel (addendum 2, 1.3)."""
    kind = np.full(truth["k2"].shape, -1, dtype=np.int8)
    kind[truth["label_capillary"]] = 2
    kind[truth["k2"] == 1] = 0
    kind[truth["k2"] == 2] = 1
    return {
        "lumen": truth["label_lumen"],
        "valid": np.ones(kind.shape, dtype=bool),
        "kind": kind,
        "large": np.asarray(truth["label_large"], dtype=bool),
        "capillary": np.asarray(truth["label_capillary"], dtype=bool),
    }


def load_set(
    arm: str,
    fields: tuple[int, ...] | None = None,
    scans: tuple[int, ...] | None = None,
    purpose: str = "train",
    family: str | None = None,
) -> TrainingSet:
    """The scans of an arm: by default the 30 that it is trained on. ``family`` names one
    family for all scans; without it each scan has the arm's own (for arm R0 the scans
    1, 3 and 5 are those without tails)."""
    spec = places.ARMS[arm]
    given = family
    dims = 2 if arm in places.ARMS_2D else 3
    held = TrainingSet(arm, dims)
    index = data.index()
    for number in fields or spec["fields"]:
        truth = data.truth(number, purpose)
        held.targets[number] = targets_2d(truth) if dims == 2 else targets_3d(truth)
        for q in scans or places.SCANS:
            family = given or places.family_of(arm, q)
            if arm == "2D-P":
                image = data.picture(number, q, purpose)
                name = str(places.picture_path(number, q).relative_to(places.cache_root()))
                digest = places.sha256_of(places.picture_path(number, q))
            else:
                scan = data.volume(number, family, q, purpose)
                image = data.projection(scan["volume"]) if dims == 2 else scan["volume"]
                name = str(
                    places.volume_path(number, family, q).relative_to(places.cache_root())
                )
                digest = index[name]["sha256"]
                if dims == 3:
                    held.tails.append(scan["tail"])
            values = image.astype(np.float32) / 255.0
            held.inputs.append(image)
            held.stats.append((float(values.mean()), float(values.std()) + 1e-6))
            held.fields.append(number)
            held.files.append({"file": name, "sha256": digest})
    return held


def window(
    rng: np.random.Generator, held: TrainingSet, augment: bool
) -> dict[str, np.ndarray]:
    """One window with its targets. The draws, in this order: the volume, the row, the
    column; then, with ``augment``: the quarter turns, the flip, gamma (on half), blur in
    the plane (on a fifth), added noise (on half), gain and offset."""
    size = WINDOW[held.dims]
    chosen = int(rng.integers(0, len(held.inputs)))
    side = held.inputs[chosen].shape[-1]
    row = int(rng.integers(0, side - size + 1))
    column = int(rng.integers(0, side - size + 1))
    cut = (Ellipsis, slice(row, row + size), slice(column, column + size))
    x = held.inputs[chosen][cut].astype(np.float32) / 255.0
    of_field = held.targets[held.fields[chosen]]
    taught = ("lumen", "valid", "kind") + (PROJECTED if held.dims == 2 else ())
    parts = {name: of_field[name][cut] for name in taught}
    if held.dims == 3:
        parts["tail"] = held.tails[chosen][cut]
    mean, std = held.stats[chosen]
    if augment:
        turns, flip = int(rng.integers(0, 4)), bool(rng.integers(0, 2))
        x = np.rot90(x, turns, axes=(-2, -1))
        parts = {name: np.rot90(part, turns, axes=(-2, -1)) for name, part in parts.items()}
        if flip:
            x = x[..., ::-1]
            parts = {name: part[..., ::-1] for name, part in parts.items()}
        if rng.random() < 0.5:
            gamma = float(np.exp(rng.uniform(-0.35, 0.35)))
            x = np.power(np.clip(x, 0.0, 1.0), gamma)
            mean, std = mean**gamma, std * gamma * max(mean, 1e-3) ** (gamma - 1.0)
        if rng.random() < 0.2:
            sigma = float(rng.uniform(0.3, 0.8))
            x = ndimage.gaussian_filter(x, (0.0,) * (held.dims - 2) + (sigma, sigma))
        if rng.random() < 0.5:
            x = x + rng.normal(0.0, float(rng.uniform(0.0, 0.08)), x.shape).astype(np.float32)
    x = (x - mean) / std
    if augment:
        x = x * float(np.exp(rng.uniform(-0.25, 0.25))) + float(rng.uniform(-0.25, 0.25))
    parts["x"] = x
    return {name: np.ascontiguousarray(part) for name, part in parts.items()}


def batch(
    rng: np.random.Generator, held: TrainingSet, augment: bool = True
) -> dict[str, torch.Tensor]:
    windows = [window(rng, held, augment) for _ in range(BATCH[held.dims])]

    def stacked(name: str, kind: Any) -> torch.Tensor:
        return torch.from_numpy(np.stack([w[name] for w in windows]).astype(kind))

    found = {
        "x": stacked("x", np.float32)[:, None],
        "lumen": stacked("lumen", np.float32)[:, None],
        "valid": stacked("valid", np.float32)[:, None],
        "kind": stacked("kind", np.int64),
    }
    if held.dims == 3:
        found["tail"] = stacked("tail", np.float32)[:, None]
    else:
        for name in PROJECTED:
            found[name] = stacked(name, np.float32)[:, None]
    return found


def cross_entropy_and_dice(
    logits: torch.Tensor, target: torch.Tensor, valid: torch.Tensor | None = None
) -> torch.Tensor:
    """Cross-entropy plus soft Dice over the valid places, as the 2D harness has it."""
    valid = torch.ones_like(target) if valid is None else valid
    each = F.binary_cross_entropy_with_logits(logits, target, reduction="none")
    entropy = (each * valid).sum() / valid.sum().clamp(min=1.0)
    p = torch.sigmoid(logits) * valid
    dice = 1.0 - (2.0 * (p * target).sum() + 1.0) / (p.sum() + (target * valid).sum() + 1.0)
    return entropy + dice


def cross_entropy_and_dice_of_an_answer(
    answer: torch.Tensor, target: torch.Tensor
) -> torch.Tensor:
    """Cross-entropy plus soft Dice of an answer that is a probability already (a product
    of probabilities has no logit of its own): the mean over the places of
    -(t log p + (1 - t) log(1 - p)), and 1 - (2 sum(p t) + 1) / (sum(p) + sum(t) + 1)."""
    p = answer.clamp(0.0, 1.0)
    entropy = F.binary_cross_entropy(p, target)
    dice = 1.0 - (2.0 * (p * target).sum() + 1.0) / (p.sum() + target.sum() + 1.0)
    return entropy + dice


def losses(logits: torch.Tensor, given: dict[str, torch.Tensor]) -> dict[str, torch.Tensor]:
    """The parts of the loss: ``lumen`` (cross-entropy plus soft Dice outside I),
    ``kind`` (cross-entropy over the places that have a kind) and, for the 3D network,
    ``tail`` (cross-entropy plus soft Dice); ``total`` = lumen + 0.5 kind + 0.5 tail.

    A 2D reference has no tail. Its two projected answers, ``large`` = p(lumen)
    (p(artery) + p(vein)) and ``capillary`` = p(lumen) p(capillary), are each held against
    their own 2D label at every pixel by cross-entropy plus soft Dice on the answer, each
    with the weight 0.5 (addendum 2, 1.3): ``total`` = lumen + 0.5 kind + 0.5 large + 0.5
    capillary. The answers are those that ``evaluate.projected`` cuts at a threshold."""
    found = {"lumen": cross_entropy_and_dice(logits[:, :1], given["lumen"], given["valid"])}
    # 3D: the kind is asked at the class voxels that the scan could show (their targets
    # are -1 elsewhere); 2D: at the pixels that have one kind
    if (given["kind"] >= 0).any():
        found["kind"] = F.cross_entropy(logits[:, 1:4], given["kind"], ignore_index=-1)
    else:
        found["kind"] = logits.sum() * 0.0
    total = found["lumen"] + WEIGHT_KIND * found["kind"]
    if "tail" in given:
        found["tail"] = cross_entropy_and_dice(logits[:, 4:5], given["tail"])
        total = total + WEIGHT_TAIL * found["tail"]
    if "large" in given:
        lumen = torch.sigmoid(logits[:, :1])
        kind = torch.softmax(logits[:, 1:4], dim=1)
        found["large"] = cross_entropy_and_dice_of_an_answer(
            lumen * (kind[:, 0:1] + kind[:, 1:2]), given["large"]
        )
        found["capillary"] = cross_entropy_and_dice_of_an_answer(
            lumen * kind[:, 2:3], given["capillary"]
        )
        total = total + WEIGHT_PROJECTED * (found["large"] + found["capillary"])
    found["total"] = total
    return found


def rate_factor(step: int, steps: int) -> float:
    """5 % linear warm-up, then a cosine down to 1 % of the rate."""
    warm = max(1, int(WARM_UP * steps))
    if step < warm:
        return (step + 1) / warm
    along = (step - warm) / max(1, steps - warm)
    return LAST_RATE + (1.0 - LAST_RATE) * 0.5 * (1.0 + float(np.cos(np.pi * along)))


def forward(net: torch.nn.Module, x: torch.Tensor) -> torch.Tensor:
    return net(x)


@torch.no_grad()
def fixed_windows_loss(net: torch.nn.Module, held: TrainingSet) -> float:
    """The lumen loss on the fixed set of 64 windows of the arm's own training volumes
    (generator ``[arm, 99]``, no changes of the values): the mean over its batches. The
    line for "trained out" reads this number and nothing else (protocol, 4.2)."""
    rng = np.random.default_rng([places.ARMS[held.arm]["number"], FIXED_SEED])
    net.eval()
    values = []
    for _ in range(FIXED_WINDOWS // BATCH[held.dims]):
        given = batch(rng, held, augment=False)
        values.append(float(losses(forward(net, given["x"]), given)["lumen"]))
    net.train()
    return float(np.mean(values))


def train(
    arm: str,
    seed: int,
    steps: int = STEPS,
    out: Path | None = None,
    fields: tuple[int, ...] | None = None,
    scans: tuple[int, ...] | None = None,
) -> dict[str, Any]:
    """Train one run and write its weights, log and record. Returns the record."""
    started, clock = places.utc(), time.time()
    out = out or places.runs_root() / run_name(arm, seed, steps)
    out.mkdir(parents=True, exist_ok=True)
    held = load_set(arm, fields, scans)
    set_seed(seed)
    rng = np.random.default_rng(generator_seed(arm, seed, steps))
    net = nets.build(arm)
    net.train()
    optimiser = torch.optim.AdamW(net.parameters(), lr=RATE, weight_decay=WEIGHT_DECAY)
    schedule = torch.optim.lr_scheduler.LambdaLR(optimiser, lambda s: rate_factor(s, steps))
    log_path = out / "log.jsonl"
    log_path.write_text("")
    curve: list[dict[str, float]] = []
    recent: dict[str, list[float]] = {}
    step_seconds: list[float] = []
    for step in range(steps):
        began = time.perf_counter()
        given = batch(rng, held)
        optimiser.zero_grad(set_to_none=True)
        parts = losses(forward(net, given["x"]), given)
        parts["total"].backward()
        optimiser.step()
        schedule.step()
        step_seconds.append(time.perf_counter() - began)
        for name, value in parts.items():
            recent.setdefault(name, []).append(float(value.detach()))
        if (step + 1) % LOG_EVERY == 0 or step + 1 == steps:
            row = {"step": step + 1}
            row.update(
                {name: round(float(np.mean(values)), 5) for name, values in recent.items()}
            )
            row["seconds_a_step"] = round(
                float(np.mean(step_seconds[-len(recent["total"]) :])), 4
            )
            curve.append(row)
            with open(log_path, "a") as handle:
                handle.write(json.dumps(row) + "\n")
            recent = {}
    torch.save(net.state_dict(), out / "weights.pt")
    record = {
        "run": out.name,
        "arm": arm,
        "arm_number": places.ARMS[arm]["number"],
        "seed": seed,
        "generator_seed": generator_seed(arm, seed, steps),
        "steps": steps,
        "network": (
            "UNet3D 8/16/32" if held.dims == 3 else "SmallUNet 16/32/64 of the 2D harness"
        ),
        "parameters": nets.parameters(net),
        "window": [places.SAMPLES] * (held.dims - 2) + [WINDOW[held.dims]] * 2,
        "batch": BATCH[held.dims],
        "rate": RATE,
        "weight_decay": WEIGHT_DECAY,
        "loss_weights": (
            {"lumen": 1.0, "kind": WEIGHT_KIND, "tail": WEIGHT_TAIL}
            if held.dims == 3
            else {
                "lumen": 1.0,
                "kind": WEIGHT_KIND,
                **dict.fromkeys(PROJECTED, WEIGHT_PROJECTED),
            }
        ),
        "family": places.ARMS[arm]["family"],
        "scans_without_tails": list(places.NO_TAIL_SCANS) if arm == "R0" else [],
        "fields": sorted(set(held.fields)),
        "volumes": len(held.inputs),
        "files": held.files,
        "curve": curve,
        "loss_first": curve[0]["total"],
        "loss_last": curve[-1]["total"],
        "fixed_windows_lumen_loss": fixed_windows_loss(net, held),
        "weights_sha256": places.sha256_of(out / "weights.pt"),
        "seconds_a_step_median": round(float(np.median(step_seconds)), 4),
        "seconds": round(time.time() - clock, 1),
        "threads": torch.get_num_threads(),
        "torch": torch.__version__,
        "load_average": list(os.getloadavg()),
        "started": started,
        "finished": places.utc(),
        "protocol_sha256": places.PROTOCOL_SHA256,
        "addenda_in_force": places.addenda_in_force(),
        "trial_on_a_few_volumes": fields is not None or scans is not None,
    }
    write_record(out, record)
    return record


def write_record(out: Path, record: dict[str, Any]) -> None:
    scratch = out / "record.tmp"
    scratch.write_text(json.dumps(record, indent=1))
    scratch.replace(out / "record.json")


def numbers(text: str | None) -> tuple[int, ...] | None:
    return tuple(int(item) for item in text.split(",")) if text else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("arm", choices=sorted(places.ARMS))
    parser.add_argument("seed", type=int)
    parser.add_argument("--steps", type=int, default=STEPS)
    parser.add_argument("--fields", default=None)
    parser.add_argument("--scans", default=None)
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    places.guard("train")
    record = train(
        args.arm,
        args.seed,
        args.steps,
        Path(args.out) if args.out else None,
        numbers(args.fields),
        numbers(args.scans),
    )
    print(
        f"{record['run']}: {record['steps']} steps, {record['seconds_a_step_median']} s a step, "
        f"loss {record['loss_first']} -> {record['loss_last']}, {record['seconds']} s"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
