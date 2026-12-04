"""Look at a network through the copy of the instrument prototype "export" (../instrument, not tuned).

The instrument cuts slabs at flat depths of its own. Here a slab is cut by bed label instead, as
the coordinator's note of 07:30 says the devices do: every piece is given the depth of the middle
of the slab that its bed belongs to before the instrument sees it.

    rule "triton":  superficial = beds 0, 1 and the drawn vessels;  deep = beds 2, 3
    rule "plex":    superficial = beds 0, 1, 2 and the drawn vessels;  deep = bed 3

Vessels between beds (label 4) go with the slab in which their middle lies by their own depth.
No motion lines (strength 0), as the note asks for pictures on which patterns are compared.
``loss``: a crude loss of capillaries that a device does not show (see ``crude_loss``).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "instrument"))
import instrument as oi  # noqa: E402

import interchange as ix  # noqa: E402
import pattern as PT  # noqa: E402

RULES = {"triton": ((0, 1), (2, 3)), "plex": ((0, 1, 2), (3,))}
PRESET = {"triton": "triton_3mm", "plex": "plex_3mm"}


def crude_loss(nodes: pd.DataFrame, segments: pd.DataFrame, seed: int, share: float, run_um: float = 55.0) -> np.ndarray:
    """Which pieces a picture shows when a device loses ``share`` of the capillary length.

    Stated loss (coordinator's note of 05:55): runs of about ``run_um`` along every vessel thinner than
    10 um that is no drawn vessel are dropped whole; a run is named by its link and its number along the
    link, and it goes when a hash of that name is below its chance. The chance is ``share`` times a factor
    between 0.5 and 1.5 that falls with the lumen (thin capillaries go first). Drawn vessels and vessels of
    10 um or more always stay. The network is not changed: this is a mask on what is drawn.
    """
    if share <= 0:
        return np.ones(len(segments), bool)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    link = segments["link"].to_numpy()
    order = np.lexsort((np.arange(len(link)), link))
    along = np.zeros(len(link))
    csum = np.cumsum(length[order])
    first = np.r_[True, link[order][1:] != link[order][:-1]]
    start = np.maximum.accumulate(np.where(first, csum - length[order], 0.0))
    along[order] = csum - start
    run = np.floor(1e3 * along / run_um).astype(np.int64)
    lumen = 2e3 * segments["radius"].to_numpy()
    thin = (segments["role"].to_numpy() != 0) & (lumen < 10.0)
    factor = np.clip(1.0 + (6.5 - lumen) / 3.0, 0.5, 1.5)
    u = PT.hash01(seed, 77001, segments["bed"].to_numpy(), link, run)
    return ~(thin & (u < share * factor))


def by_label(nodes: pd.DataFrame, segments: pd.DataFrame, rule: str, keep: np.ndarray | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tables in which every piece lies at the depth of the slab of its bed (0.05 or 0.15 mm)."""
    upper, _lower = RULES[rule]
    seg = segments if keep is None else segments[keep]
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    depth = nodes["depth"].to_numpy()
    bed = seg["bed"].to_numpy()
    mid = 0.5 * (depth[a] + depth[b])
    in_upper = np.isin(bed, upper) | (seg["role"].to_numpy() == 0) | ((bed == 4) & (mid < (0.091 if rule == "triton" else 0.136)))
    n = len(seg)
    flat = pd.DataFrame({
        "x": np.r_[nodes["x"].to_numpy()[a], nodes["x"].to_numpy()[b]],
        "y": np.r_[nodes["y"].to_numpy()[a], nodes["y"].to_numpy()[b]],
        "depth": np.r_[np.where(in_upper, 0.05, 0.15), np.where(in_upper, 0.05, 0.15)],
    })
    out = seg.reset_index(drop=True).copy()
    out["a"], out["b"] = np.arange(n), n + np.arange(n)
    return flat, out


def render(prefix: str | Path, rule: str = "triton", seed: int = 1, loss: float = 0.0, centre=None) -> dict[str, np.ndarray]:
    """The superficial and the deep slab of a network as 8-bit pictures."""
    nodes, segments, meta = ix.load(prefix)
    keep = crude_loss(nodes, segments, int(meta["seed"]), loss) if loss > 0 else None
    flat, seg = by_label(nodes, segments, rule, keep)
    preset = oi.PRESETS[PRESET[rule]]
    scene = oi.Scene(flat, seg, meta, preset, centre=centre)
    shot = oi.render(scene, seed=seed, strengths={"motion": 0.0}, slabs=("superficial", "deep"))
    return {k: np.asarray(shot.images[k]) for k in ("superficial", "deep")}


if __name__ == "__main__":
    from PIL import Image

    prefix, out = sys.argv[1], sys.argv[2]
    rule = sys.argv[3] if len(sys.argv) > 3 else "triton"
    loss = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    pics = render(prefix, rule, loss=loss)
    for name, pic in pics.items():
        Image.fromarray(pic.astype(np.uint8)).save(f"{out}_{rule}_{name}.png")
        print(name, pic.shape, pic.dtype, float(pic.mean()))
