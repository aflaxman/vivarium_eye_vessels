"""The network of experiment 3D-2 and its training.

    net.py train FAMILY SEED [STEPS]     -> runs/FAMILY_sSEED[_STEPS]/{weights.pt, log.jsonl, record.json}

A 3D U-Net of three levels (16, 32 and 64 channels) reads windows of the whole depth and 64 x 64
A-scans, one number a voxel out: vessel or not. It is taught on the scans of the training eyes in
one family of depth physics. A voxel of a vessel that the scan cannot show counts for nothing."""

from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path

THREADS = int(os.environ.get("THREADS", 2))
os.environ.setdefault("OMP_NUM_THREADS", str(THREADS))
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

torch.set_num_threads(THREADS)
HERE = Path(__file__).resolve().parents[1]
RUNS = Path(os.environ.get("T3D_RUNS", HERE / "runs"))
WIDTH, WINDOW, BATCH, STEPS = 16, 64, 2, 16000
RATE, WARM_UP, LAST_RATE, DECAY = 2e-3, 0.05, 0.01, 1e-4
LAST = torch.channels_last_3d


def block(a: int, b: int) -> nn.Sequential:
    layers = []
    for c in (a, b):
        layers += [nn.Conv3d(c, b, 3, padding=1), nn.GroupNorm(4, b), nn.ReLU(inplace=True)]
    return nn.Sequential(*layers)


class UNet(nn.Module):
    def __init__(self, w: int = WIDTH) -> None:
        super().__init__()
        self.down1, self.down2, self.deep = block(1, w), block(w, 2 * w), block(2 * w, 4 * w)
        self.up2, self.up1, self.head = block(6 * w, 2 * w), block(3 * w, w), nn.Conv3d(w, 1, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        a = self.down1(x)
        b = self.down2(F.max_pool3d(a, (1, 2, 2)))
        c = self.deep(F.max_pool3d(b, 2))
        up = lambda t, like: F.interpolate(t, size=like.shape[2:], mode="trilinear")
        b = self.up2(torch.cat([up(c, b), b], 1))
        return self.head(self.up1(torch.cat([up(b, a), a], 1)))[:, 0]


def reading(volume: np.ndarray) -> np.ndarray:
    """What a network reads for each of the 256 bytes of a volume: the square root of the byte, with
    the mean 0 and the spread 1 over the whole volume."""
    root = np.sqrt(np.arange(256, dtype=np.float32) / 255.0)
    count = np.bincount(volume.ravel(), minlength=256) / volume.size
    mean = float((count * root).sum())
    spread = math.sqrt(float((count * (root - mean) ** 2).sum()))
    return (root - mean) / max(spread, 1e-6)


def answer(net: nn.Module, volume: np.ndarray) -> np.ndarray:
    """The answer of a network for a whole volume, as bytes (255: surely a vessel)."""
    with torch.no_grad(), torch.autocast("cpu", dtype=torch.bfloat16):
        x = torch.from_numpy(reading(volume)[volume])[None, None].to(memory_format=LAST)
        y = torch.sigmoid(net(x).float())[0].numpy()
    return np.rint(y * 255).astype(np.uint8)


def load(folder: str | Path) -> nn.Module:
    net = UNet()
    net.load_state_dict(torch.load(Path(folder) / "weights.pt", weights_only=True))
    return net.eval().to(memory_format=LAST)


class Windows:
    """Windows of the training scans: half of them about a vessel that lies under another."""

    def __init__(self, name: str, seed: list[int]) -> None:
        import data

        self.g, self.scans = np.random.default_rng(seed), data.Scans(name)
        self.truth = [data.truth_of(e) for e in self.scans.eyes]
        self.at = [np.flatnonzero((t["vessel"] & t["under"]).any(axis=0)) for t in self.truth]
        volumes = self.scans.volumes
        self.readings = [[reading(np.asarray(v)) for v in of_an_eye] for of_an_eye in volumes]

    def one(self) -> tuple[np.ndarray, ...]:
        g, n, w = self.g, 300, WINDOW
        i, q = int(g.integers(len(self.truth))), int(g.integers(self.scans.scans))
        if g.random() < 0.5:
            r, c = divmod(int(self.at[i][g.integers(len(self.at[i]))]), n)
            r, c = (int(np.clip(v - g.integers(w), 0, n - w)) for v in (r, c))
        else:
            r, c = (int(v) for v in g.integers(0, n - w + 1, 2))
        cut = (slice(None), slice(r, r + w), slice(c, c + w))
        t = self.truth[i]
        vessel, under = t["vessel"][cut], t["under"][cut]
        x = self.readings[i][q][np.asarray(self.scans.volumes[i, q][cut])]
        parts = [x, vessel, under, ~(vessel & ~self.scans.shown(i, q)[cut])]
        for axis in (1, 2):
            if g.random() < 0.5:
                parts = [np.flip(p, axis) for p in parts]
        return tuple(np.ascontiguousarray(p, dtype=np.float32) for p in parts)

    def batch(self) -> list[torch.Tensor]:
        return [torch.from_numpy(np.stack(p)) for p in zip(*(self.one() for _ in range(BATCH)))]


def loss_of(z: torch.Tensor, y: torch.Tensor, under: torch.Tensor, counts: torch.Tensor) -> torch.Tensor:
    """Cross-entropy, three times as heavy under another vessel, and one less the overlap (Dice),
    once over all voxels and once over those under another vessel."""
    weight = counts * (1 + 2 * under)
    total = (F.binary_cross_entropy_with_logits(z, y, reduction="none") * weight).sum() / weight.sum()
    p = torch.sigmoid(z)
    for m in (counts, counts * under):
        total = total + 0.5 * (1 - (2 * (p * y * m).sum() + 1) / (((p + y) * m).sum() + 1))
    return total


def train(family: str, seed: int, steps: int = STEPS) -> Path:
    from data import FAMILIES

    out = RUNS / (f"{family}_s{seed}" + ("" if steps == STEPS else f"_{steps}"))
    if (out / "weights.pt").exists():
        return out
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(1000 * FAMILIES[family] + seed)
    net = UNet().to(memory_format=LAST)
    opt = torch.optim.AdamW(net.parameters(), lr=RATE, weight_decay=DECAY)
    rate = lambda k: min(1.0, (k + 1) / (WARM_UP * steps)) * (LAST_RATE + (1 - LAST_RATE) * 0.5 * (1 + math.cos(math.pi * k / steps)))
    plan = torch.optim.lr_scheduler.LambdaLR(opt, rate)
    first, seconds, kept = 0, 0.0, out / "kept.pt"
    if kept.exists():  # taken up again: the windows go on with a generator of their own
        state = torch.load(kept, weights_only=False)
        net.load_state_dict(state["net"]), opt.load_state_dict(state["opt"]), plan.load_state_dict(state["plan"])
        first, seconds = state["step"], state["seconds"]
    windows = Windows(f"train_{family}", [FAMILIES[family], seed, steps, first])
    start, recent = time.time(), []
    for k in range(first, steps):
        x, y, under, counts = windows.batch()
        opt.zero_grad(set_to_none=True)
        with torch.autocast("cpu", dtype=torch.bfloat16):
            z = net(x[:, None].to(memory_format=LAST))
        loss = loss_of(z.float(), y, under, counts)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step(), plan.step()
        recent.append(loss.item())
        if (k + 1) % 200 == 0:
            with open(out / "log.jsonl", "a") as f:
                f.write(json.dumps({"step": k + 1, "loss": round(float(np.mean(recent)), 5), "s": round(seconds + time.time() - start)}) + "\n")
            recent = []
        if (k + 1) % 2000 == 0 and k + 1 < steps:
            torch.save({"net": net.state_dict(), "opt": opt.state_dict(), "plan": plan.state_dict(), "step": k + 1, "seconds": seconds + time.time() - start}, str(kept) + ".tmp")
            os.replace(str(kept) + ".tmp", kept)
    record = {"family": family, "seed": seed, "steps": steps, "width": WIDTH, "window": WINDOW, "batch": BATCH, "threads": THREADS,
              "numbers": sum(p.numel() for p in net.parameters()), "seconds": round(seconds + time.time() - start), "torch": torch.__version__, "taken_up_at": first}  # fmt: skip
    (out / "record.json").write_text(json.dumps(record, indent=1))
    torch.save(net.state_dict(), str(out / "weights.pt") + ".tmp")
    os.replace(str(out / "weights.pt") + ".tmp", out / "weights.pt")
    kept.unlink(missing_ok=True)
    return out


if __name__ == "__main__":
    print(train(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else STEPS))
