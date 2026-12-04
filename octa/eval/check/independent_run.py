"""Audit, task 4, second kind of reproduction: the two Giarratano rows made again WITHOUT the
colleague's code. Own reading of the files, own split table (typed from the protocol: files 1-21
train, 22-30 threshold, 31-55 test), own small U-Net, own augmentation and training loop, own
threshold choice, own Dice and clDice (check_metrics.my_thin). Nothing is imported from eval/code.

    python -I independent_run.py sup     U-Net on the 21 real training regions
    python -I independent_run.py sim     U-Net on the earlier simulator's 450 images, label 'all'

Expected if the harness's rows are right: about the same Dice (0.899 and 0.846), not the same
digits: another network, another training.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_metrics import my_cldice, my_dice, my_thin  # noqa: E402  (the audit's own scores; imports metrics.py only to test it)

OCTA = HERE.parent.parent
GIA = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
SIM = HERE.parent / "simsets" / "kreitner2024"
torch.set_num_threads(1)


def read_grey(p: Path) -> np.ndarray:
    return np.array(Image.open(p).convert("L"), dtype=np.float32) / 255.0


def read_mask(p: Path) -> np.ndarray:
    return np.array(Image.open(p).convert("L")) > 127


def giarratano(first: int, last: int) -> list[tuple[np.ndarray, np.ndarray]]:
    return [(read_grey(GIA / "original_images" / f"{i}.tif"), read_mask(GIA / "segmented_images" / f"{i}.png")) for i in range(first, last + 1)]


class Block(nn.Sequential):
    def __init__(self, a: int, b: int) -> None:
        super().__init__(nn.Conv2d(a, b, 3, padding=1), nn.InstanceNorm2d(b, affine=True), nn.LeakyReLU(0.1),
                         nn.Conv2d(b, b, 3, padding=1), nn.InstanceNorm2d(b, affine=True), nn.LeakyReLU(0.1))


class Net(nn.Module):
    """Three-level U-Net, 20 / 40 / 80 channels, transposed convolutions upwards (about 0.19 M parameters)."""

    def __init__(self) -> None:
        super().__init__()
        self.d0, self.d1, self.d2 = Block(1, 20), Block(20, 40), Block(40, 80)
        self.u1, self.u0 = nn.ConvTranspose2d(80, 40, 2, stride=2), nn.ConvTranspose2d(40, 20, 2, stride=2)
        self.m1, self.m0 = Block(80, 40), Block(40, 20)
        self.out = nn.Conv2d(20, 1, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h, w = x.shape[-2:]
        x = F.pad(x, (0, (-w) % 4, 0, (-h) % 4), mode="replicate")
        a = self.d0(x)
        b = self.d1(F.avg_pool2d(a, 2))
        c = self.d2(F.avg_pool2d(b, 2))
        b = self.m1(torch.cat([self.u1(c), b], 1))
        a = self.m0(torch.cat([self.u0(b), a], 1))
        return self.out(a)[..., :h, :w]


def standardise(x: np.ndarray) -> np.ndarray:
    return (x - x.mean()) / (x.std() + 1e-6)


def train(pairs: list, steps: int, crop: int, seed: int) -> Net:
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    net = Net()
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=3e-3, total_steps=steps)
    net.train()
    for step in range(steps):
        xs, ys = [], []
        for _ in range(4):
            img, lab = pairs[int(rng.integers(len(pairs)))]
            y0, x0 = int(rng.integers(img.shape[0] - crop + 1)), int(rng.integers(img.shape[1] - crop + 1))
            x, y = img[y0 : y0 + crop, x0 : x0 + crop], lab[y0 : y0 + crop, x0 : x0 + crop]
            k = int(rng.integers(4))
            x, y = np.rot90(x, k), np.rot90(y, k)
            if rng.random() < 0.5:
                x, y = x[::-1], y[::-1]
            x = np.clip(x, 0, 1) ** float(rng.uniform(0.75, 1.35))  # contrast
            x = standardise(x) * float(rng.uniform(0.8, 1.25)) + float(rng.normal(0, 0.15))
            if rng.random() < 0.5:
                x = x + rng.normal(0, float(rng.uniform(0, 0.3)), x.shape)
            xs.append(np.ascontiguousarray(x, np.float32)), ys.append(np.ascontiguousarray(y, np.float32))
        xb, yb = torch.from_numpy(np.stack(xs))[:, None], torch.from_numpy(np.stack(ys))[:, None]
        logit = net(xb)
        p = torch.sigmoid(logit)
        loss = F.binary_cross_entropy_with_logits(logit, yb) + 1 - (2 * (p * yb).sum() + 1) / (p.sum() + yb.sum() + 1)
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
    return net.eval()


@torch.no_grad()
def predict(net: Net, pairs: list) -> list[np.ndarray]:
    return [torch.sigmoid(net(torch.from_numpy(standardise(img))[None, None]))[0, 0].numpy() for img, _ in pairs]


def main(kind: str) -> None:
    t0 = time.time()
    test = giarratano(31, 55)
    if kind == "sup":
        train_pairs, select = giarratano(1, 21), giarratano(22, 30)
        steps, stored = 1000, "sup__giarratano__unet__s0"
    else:
        ids = sorted(p.stem for p in (SIM / "images").glob("*.png"))
        pairs = [(read_grey(SIM / "images" / f"{i}.png"), read_mask(SIM / "labels" / "all" / f"{i}.png")) for i in ids]
        train_pairs, select = pairs[:450], pairs[450:]
        steps, stored = 2000, "sim__kreitner__giarratano__unet__s0"
    net = train(train_pairs, steps, 88, seed=0)
    probs = predict(net, select)
    scores = {round(t, 2): float(np.mean([my_dice(p >= t, lab) for p, (_, lab) in zip(probs, select)])) for t in np.arange(0.05, 0.96, 0.05)}
    thr = max(scores, key=scores.get)
    probs = predict(net, test)
    dice = [my_dice(p >= thr, lab) for p, (_, lab) in zip(probs, test)]
    cld = [my_cldice(p >= thr, lab, my_thin(p >= thr), my_thin(lab))[0] for p, (_, lab) in zip(probs, test)]
    frac = float(np.mean([(p >= thr).mean() for p in probs]))
    old = json.loads((HERE.parent / "runs" / f"{stored}.json").read_text())["summary"]
    out = {"kind": kind, "parameters": sum(p.numel() for p in net.parameters()), "steps": steps, "threshold": thr, "select_score": scores[thr],
           "dice": float(np.mean(dice)), "dice_sd": float(np.std(dice, ddof=1)), "cldice": float(np.mean(cld)), "pred_fraction": frac,
           "harness_dice": old["dice"]["mean"], "harness_cldice": old["cldice"]["mean"], "harness_pred_fraction": old["pred_fraction"]["mean"], "seconds": time.time() - t0}
    (HERE / "out" / f"independent_run_{kind}.json").write_text(json.dumps(out, indent=1))
    print(f"INDEPENDENT {kind}: Dice {out['dice']:.4f} +- {out['dice_sd']:.4f} (harness {out['harness_dice']:.4f}); clDice {out['cldice']:.4f} ({out['harness_cldice']:.4f}); "
          f"predicted fraction {frac:.3f} ({out['harness_pred_fraction']:.3f}); threshold {thr}; {out['parameters']} parameters; {out['seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
