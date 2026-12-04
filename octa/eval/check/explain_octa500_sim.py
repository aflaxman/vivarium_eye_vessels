"""Audit, task 5: why does the network trained on the earlier simulator's public images score 0.785
on OCTA-500 here, where its authors report 0.866? Diagnostics with the SAVED weights (no training):

  a. the threshold: Dice on the 50 test eyes at every threshold (a diagnosis, not a selection);
  b. the authors' post-processing: connected components under 10 px removed (their 160 px at 1216);
  c. their scoring: prediction and label brought to 1216 px with bilinear interpolation and cut at 0.5;
  d. width: the prediction eroded by one pixel, and the share of the label's skeleton that is found.

    python -I explain_octa500_sim.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import metrics  # noqa: E402
import models  # noqa: E402
import train  # noqa: E402

torch.set_num_threads(1)
lines = []


def say(t: str = "") -> None:
    print(t, flush=True)
    lines.append(t)


def dice(a: np.ndarray, b: np.ndarray) -> float:
    return float(2 * (a & b).sum() / max(a.sum() + b.sum(), 1))


def remove_small(m: np.ndarray, n: int) -> np.ndarray:
    lab, k = ndi.label(m, structure=np.ones((3, 3), bool))
    if k == 0:
        return m
    sizes = np.bincount(lab.ravel())
    keep = sizes >= n
    keep[0] = False
    return keep[lab]


def up4(a: np.ndarray) -> np.ndarray:
    t = torch.from_numpy(a.astype(np.float32))[None, None]
    return torch.nn.functional.interpolate(t, scale_factor=4, mode="bilinear", align_corners=False)[0, 0].numpy()


test = datasets.load("octa500_3m", "test")
for tag in ("kreitner", "kreitnerstroke"):
    rec = json.loads((HERE.parent / "runs" / f"sim__{tag}__octa500_3m__unet__s0.json").read_text())
    model = models.build("unet")
    model.load_state_dict(torch.load(HERE.parent / "weights" / f"{tag}__octa500_3m__unet__s0.pt", map_location="cpu", weights_only=True))
    probs = train.predict(model, test)
    thr = rec["threshold"]
    base = float(np.mean([dice(p >= thr, s.target) for p, s in zip(probs, test)]))
    say(f"== weights of sim__{tag}__octa500_3m__unet__s0: stored Dice {rec['summary']['dice']['mean']:.4f} at threshold {thr}; again from the saved weights {base:.4f}")
    sweep = {t: float(np.mean([dice(p >= t, s.target) for p, s in zip(probs, test)])) for t in train.THRESHOLDS}
    best_t = max(sweep, key=sweep.get)
    say("   a. Dice on the test eyes by threshold: " + ", ".join(f"{t}: {v:.3f}" for t, v in sweep.items() if t in (0.3, 0.4, 0.5, 0.55, 0.6, 0.7, 0.8, 0.9, 0.95)))
    say(f"      best threshold on the test eyes themselves {best_t}: {sweep[best_t]:.4f} ({sweep[best_t] - base:+.4f} against the threshold from the simulated images)")
    for n in (5, 10, 20, 40):
        v = float(np.mean([dice(remove_small(p >= thr, n), s.target) for p, s in zip(probs, test)]))
        say(f"   b. components under {n:2d} px removed: {v:.4f} ({v - base:+.4f})")
    hi = float(np.mean([dice(remove_small(up4(p) >= thr, 160), up4(s.target) >= 0.5) for p, s in zip(probs, test)]))
    hi0 = float(np.mean([dice(up4(p) >= thr, up4(s.target) >= 0.5) for p, s in zip(probs, test)]))
    say(f"   c. scored at 1216 px (probabilities and label interpolated, label cut at 0.5): {hi0:.4f} ({hi0 - base:+.4f}); with components under 160 px removed {hi:.4f} ({hi - base:+.4f})")
    er = float(np.mean([dice(ndi.binary_erosion(p >= thr), s.target) for p, s in zip(probs, test)]))
    pf = float(np.mean([(p >= thr).mean() for p in probs]))
    lf = float(np.mean([s.target.mean() for s in test]))
    tsens = float(np.mean([(metrics.skeleton(s.target) & (p >= thr)).sum() / metrics.skeleton(s.target).sum() for p, s in zip(probs, test)]))
    tprec = float(np.mean([(metrics.skeleton(p >= thr) & s.target).sum() / max(metrics.skeleton(p >= thr).sum(), 1) for p, s in zip(probs, test)]))
    inside = float(np.mean([((p >= thr) & s.target).sum() / s.target.sum() for p, s in zip(probs, test)]))
    say(f"   d. predicted fraction {pf:.4f}, labelled {lf:.4f}; share of the label that is predicted {inside:.3f}; share of the label's skeleton that is predicted {tsens:.3f}; "
        f"share of the prediction's skeleton inside the label {tprec:.3f}; Dice of the prediction eroded by one pixel {er:.4f}")
    upper = 2 * lf / (pf + lf)
    say(f"      if every labelled pixel were predicted, this predicted fraction would allow a Dice of at most {upper:.3f}")
(HERE / "out" / "explain_octa500_sim.log").write_text("\n".join(lines) + "\n")
