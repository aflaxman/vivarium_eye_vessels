"""Centres of real and simulated pictures whose grain is their own or that of the other kind.

    python make_swaps.py SPEC.json OUT_FOLDER

SPEC has "seed", "readers", "greys", "real" and "simulated" {name: picture} (the same number of each). Every reader
sees every picture once: half of each kind as they are, half with the grain of the dark middle of one of the other
kind in the place of their own, 100 um and more inside the rim, blended over 40 um. The key goes to key/key.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "look2p"), "/dev/shm/look2"]
from greys2 import at_the_tissue  # noqa: E402
from make_parts import sheet  # noqa: E402
from make_wholes import grey  # noqa: E402
from grain_mid import middle  # noqa: E402


def inside(picture: np.ndarray) -> np.ndarray:
    mask, um = middle(picture / 255.0)
    return nd.distance_transform_edt(mask) * um


def grain(picture: np.ndarray, rng: np.random.Generator, tile: int = 26) -> np.ndarray:
    """A field of the grain of a dark middle: squares of it from random places 90 um and more inside its rim."""
    far = inside(picture)
    y, x = np.nonzero(nd.minimum_filter((far > 90).astype(np.uint8), size=tile + 1))
    out = np.zeros_like(picture)
    oy, ox = rng.integers(0, tile, 2)
    for i in range(-1, 300 // tile + 1):
        for j in range(-1, 300 // tile + 1):
            k = int(rng.integers(len(y)))
            t, l = i * tile + oy, j * tile + ox
            t0, l0, t1, l1 = max(t, 0), max(l, 0), min(t + tile, 300), min(l + tile, 300)
            if t1 > t0 and l1 > l0:
                sy, sx = y[k] - tile // 2 + (t0 - t), x[k] - tile // 2 + (l0 - l)
                out[t0:t1, l0:l1] = picture[sy : sy + t1 - t0, sx : sx + l1 - l0]
    return out


def swapped(own: np.ndarray, other: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    w = nd.gaussian_filter((inside(own) > 100).astype(float), 2.0) * (inside(own) > 60)
    return np.clip(np.rint(own * (1 - w) + w * grain(other, rng)), 0, 255).astype(np.uint8)


def main() -> None:
    spec, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    (out / "key").mkdir(parents=True)
    rng = np.random.default_rng(int(spec["seed"]))
    reference = grey(spec["greys"])
    of = {k: {n: at_the_tissue(grey(p), reference) for n, p in spec[k].items()} for k in ("real", "simulated")}
    turned = lambda s: (np.fliplr if rng.integers(2) else (lambda v: v))(np.rot90(s, int(rng.integers(4))))
    key = []
    for reader in range(1, int(spec["readers"]) + 1):
        folder = out / f"reader_{reader}"
        folder.mkdir()
        chosen = []
        for kind, pictures in of.items():
            other = of["simulated" if kind == "real" else "real"]
            names = sorted(pictures)
            half = [(i + reader) % 2 == 0 for i in range(len(names))]
            for n, swap in zip(names, half):
                chosen.append((kind, n, str(rng.choice(sorted(other))) if swap else None))
        squares = []
        for i in rng.permutation(len(chosen)):
            kind, n, grain_of = chosen[i]
            p = of[kind][n]
            q = swapped(p, of["simulated" if kind == "real" else "real"][grain_of], rng) if grain_of else p
            squares.append(turned(q[75:225, 75:225]))
            key.append({"reader": reader, "tile": len(squares), "kind": kind, "picture": n, "grain": grain_of or "its own", "part": "swapped" if grain_of else "as it is", "where": grain_of or "own"})
        sheet(squares, 1, 3, 4).save(folder / "sheet_1.png")
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(len(key), "squares,", len(chosen), "a reader")


if __name__ == "__main__":
    main()
