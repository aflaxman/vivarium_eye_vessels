"""E35 scout: seconds per training step, peak memory and the first steps of the pre-training recipe for the
harness's U-Net at several widths. SIMULATED PICTURES ONLY: this script loads no real picture (the guard of the
few-label experiments is installed all the same, so that nothing of a test part could be opened in this process).

The loop is train.fit() of the harness line for line (seed, windows, augmentation, loss, AdamW, warm-up and cosine of
a run of --total-steps steps), stopped after --max-steps steps or --max-seconds seconds. Nothing is saved but one
JSON file of numbers in the scout's own folder; no network is written to disk.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent.parent
sys.path.insert(0, str(EVAL / "draws" / "build" / "code"))

import fd_guards as guards  # noqa: E402  (puts the harness on the path through fd_paths)

guards.install()

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import datasets  # noqa: E402
import models  # noqa: E402
import simset  # noqa: E402
import train  # noqa: E402


class DeeperUNet(nn.Module):
    """The harness's SmallUNet with one more pooling (four levels); same blocks, same up-sampling."""

    stride = 8

    def __init__(self, channels: tuple[int, int, int, int]) -> None:
        super().__init__()
        c0, c1, c2, c3 = channels
        dc = models._double_conv
        self.enc0, self.enc1, self.enc2 = dc(1, c0), dc(c0, c1), dc(c1, c2)
        self.bottom = dc(c2, c3)
        self.dec2, self.dec1, self.dec0 = dc(c3 + c2, c2), dc(c2 + c1, c1), dc(c1 + c0, c0)
        self.head = nn.Conv2d(c0, 1, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        up = lambda a, like: F.interpolate(a, size=like.shape[-2:], mode="bilinear", align_corners=False)  # noqa: E731
        e0 = self.enc0(x)
        e1 = self.enc1(F.max_pool2d(e0, 2))
        e2 = self.enc2(F.max_pool2d(e1, 2))
        b = self.bottom(F.max_pool2d(e2, 2))
        d2 = self.dec2(torch.cat([up(b, e2), e2], 1))
        d1 = self.dec1(torch.cat([up(d2, e1), e1], 1))
        d0 = self.dec0(torch.cat([up(d1, e0), e0], 1))
        return self.head(d0)


def rss_mb() -> float:
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmRSS:"):
            return float(line.split()[1]) / 1024.0
    return float("nan")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--set", required=True)
    ap.add_argument("--channels", required=True)
    ap.add_argument("--crop", type=int, required=True)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--total-steps", type=int, default=2000)
    ap.add_argument("--max-steps", type=int, default=35)
    ap.add_argument("--max-seconds", type=float, default=240.0)
    ap.add_argument("--skip", type=int, default=5, help="steps left out of the timing (warm-up of the process)")
    a = ap.parse_args()

    torch.set_num_threads(a.threads)
    load_before = os.getloadavg()
    channels = tuple(int(c) for c in a.channels.split(","))
    info = replace(datasets.INFO["octa500_3m"], crop=a.crop)
    t_load = time.perf_counter()
    samples, warnings = simset.load(Path(a.set), info, "train")
    items = train.make_items(samples)
    t_load = time.perf_counter() - t_load
    rss_set = rss_mb()

    train.set_seed(a.seed)  # as train.run_and_score: seed, then the network
    model = models.SmallUNet(channels) if len(channels) == 3 else DeeperUNet(channels)
    n_par = models.count_parameters(model)

    # train.fit(), with a stop
    train.set_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    model.train().to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    steps = a.total_steps
    warm = max(1, int(0.05 * steps))

    def rate(step: int) -> float:
        if step < warm:
            return (step + 1) / warm
        t = (step - warm) / max(1, steps - warm)
        return 0.01 + 0.99 * 0.5 * (1.0 + np.cos(np.pi * t))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, rate)
    losses, times, gnorms, rss = [], [], [], []
    t0 = time.perf_counter()
    for step in range(min(a.max_steps, steps)):
        ts = time.perf_counter()
        x, y, v = train.batch(rng, items, a.crop, info.norm_scope)
        opt.zero_grad(set_to_none=True)
        loss = train.loss_fn(models.forward_padded(model, x), y, v)
        loss.backward()
        opt.step()
        sched.step()
        losses.append(loss.item())
        times.append(time.perf_counter() - ts)
        gnorms.append(float(torch.sqrt(sum((p.grad.detach() ** 2).sum() for p in model.parameters() if p.grad is not None))))  # outside the clock
        if step % 10 == 0:
            rss.append(rss_mb())
        if time.perf_counter() - t0 > a.max_seconds:
            break
    wall = time.perf_counter() - t0
    tt = np.array(times[a.skip:])
    ll = np.array(losses)
    blocks = [float(ll[i:i + 20].mean()) for i in range(0, len(ll) - 19, 20)]
    out = {
        "name": a.name, "set": a.set, "set_pictures_train": len(samples), "set_warnings": warnings, "channels": list(channels),
        "class": type(model).__name__, "parameters": n_par, "times_the_harness_network": n_par / 118305.0,
        "crop": a.crop, "batch": train.BATCH, "threads": torch.get_num_threads(), "threads_env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OCTA_EVAL_THREADS")},
        "seed": a.seed, "lr": a.lr, "schedule_of_steps": steps, "warm_up_steps": warm, "steps_run": len(losses), "wall_s": wall, "set_load_s": t_load,
        "seconds_per_step": {"n": int(len(tt)), "mean": float(tt.mean()), "median": float(np.median(tt)), "sd": float(tt.std(ddof=1)), "min": float(tt.min()), "max": float(tt.max()),
                             "p10": float(np.quantile(tt, 0.1)), "p90": float(np.quantile(tt, 0.9)), "steps_left_out": a.skip},
        "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, "rss_mb_after_loading_the_set": rss_set, "rss_mb_during": rss[-3:],
        "loss_first_20": float(ll[:20].mean()) if len(ll) >= 20 else None, "loss_last_20": float(ll[-20:].mean()) if len(ll) >= 20 else None,
        "loss_by_20_steps": blocks, "loss_min": float(ll.min()), "loss_max": float(ll.max()), "loss_not_finite": int((~np.isfinite(ll)).sum()),
        "largest_rise_between_blocks_of_20": float(max([b - a_ for a_, b in zip(blocks, blocks[1:])], default=0.0)),
        "grad_norm_by_20_steps": [float(np.mean(gnorms[i:i + 20])) for i in range(0, len(gnorms) - 19, 20)], "grad_norm_max": float(max(gnorms)),
        "losses": [round(float(x), 6) for x in losses], "step_seconds": [round(float(x), 5) for x in times],
        "load_average_before": load_before, "load_average_after": os.getloadavg(), "torch": torch.__version__, "mkldnn": bool(torch.backends.mkldnn.is_available()),
        "utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
    }
    (HERE / f"m_{a.name}.json").write_text(json.dumps(out, indent=1))
    s = out["seconds_per_step"]
    print(f"{a.name}: params {n_par} ({n_par / 118305:.2f}x) crop {a.crop} threads {torch.get_num_threads()} steps {len(losses)} s/step mean {s['mean']:.4f} median {s['median']:.4f} "
          f"sd {s['sd']:.4f} min {s['min']:.4f} max {s['max']:.4f} peak {out['peak_rss_mb']:.0f} MB loss first20 {out['loss_first_20']} last20 {out['loss_last_20']} load {load_before[0]:.2f}->{os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
