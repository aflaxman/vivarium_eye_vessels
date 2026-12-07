"""Is the largest value of the instrument's en face share over each slab today's 2D lumen
label (labels.labels of the snapshot)? For two presets, a still and a moving scan.

Usage: label_check.py OUT_JSON EYE [EYE ...]   (simulated prototype eyes at 3 mm)

Two readings are held against the label: tubes.slab_label(tubes.slab_cover(...)), and a
plain one written here that uses neither.
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

import numpy as np

from common import prefix_of, read_scene

from vivarium_eye_vessels.octa import acquire, labels, randomise  # noqa: E402

import tubes as tb  # noqa: E402

PRESETS = ("plex_3mm", "angiovue_3mm")
F = 4


def plain_label(cover: np.ndarray, scene: Any, slab: str, shifts: list) -> np.ndarray:
    """At every fine pixel of every A-scan the largest cover over the cells of the slab at
    that A-scan, read where each volume read it; the mean over the volumes; then the mean
    of the sixteen fine pixels of the A-scan. In 64-bit numbers."""
    grid, of_slab = scene.grid, scene.slabs[slab]
    n, margin = int(grid.a_scans), int(grid.margin_px)
    k = grid.k_top + np.arange(grid.cells)
    holds = (of_slab.first[None] <= k[:, None, None]) & (k[:, None, None] < of_slab.end[None])
    total = np.zeros((F * n, F * n))
    own = margin + F * np.arange(n)
    for shift in shifts:
        sx = np.zeros((n, n), dtype=np.int64) if shift is None else shift[..., 0].astype(int)
        sy = np.zeros((n, n), dtype=np.int64) if shift is None else shift[..., 1].astype(int)
        rows, columns = own[:, None] - sy, own[None, :] + sx
        for di in range(F):
            for dj in range(F):
                read = cover[:, rows + di, columns + dj]
                total[di::F, dj::F] += np.where(holds, read, 0).max(axis=0)
    share = total / (255.0 * len(shifts))
    return share.reshape(n, F, n, F).mean(axis=(1, 3))


def check(eye: int, preset: str) -> dict[str, Any]:
    start = time.time()
    scene = read_scene(prefix_of(eye), preset)
    grid = scene.grid
    cover = tb.en_face(scene)
    cells_same = all(
        np.array_equal(cover[n], scene.cell(int(grid.k_top + n)).cover)
        for n in range(grid.cells)
    )
    found: dict[str, Any] = {
        "eye": eye,
        "preset": preset,
        "en_face_shape": list(cover.shape),
        "en_face_is_the_cover_of_every_cell": bool(cells_same),
        "volumes_of_a_scan": int(scene.preset.volumes),
        "slabs": {},
    }
    shots: dict[str, Any] = {
        "still": (1, acquire.acquire(scene, 1, randomise.Acquisition(motion=0.0)))
    }
    for seed in range(2, 14):
        shot = acquire.acquire(scene, seed, randomise.Acquisition(motion=3.0))
        moved = [
            int(np.any(v["shift_px"] != 0, axis=-1).sum()) for v in shot.record["volumes"]
        ]
        if moved and all(moved):
            shots["moving"] = (seed, shot)
            found["moving"] = {"scan_seed": seed, "motion": 3.0, "a_scans_displaced": moved}
            break
    for name, (seed, shot) in shots.items():
        truth_2d = labels.labels(scene, shot, policies=False)
        shifts = [np.asarray(v["shift_px"]) for v in shot.record["volumes"]]
        if not shifts:
            shifts = [None] * int(scene.preset.volumes)
        for slab in scene.slabs:
            theirs = truth_2d[f"lumen_{slab}"]
            via = tb.slab_label([tb.slab_cover(cover, scene, slab, s) for s in shifts])
            plain = plain_label(cover, scene, slab, shifts)
            entry = {
                "scan_seed": seed,
                "tubes_py_same_as_label": bool(np.array_equal(via, theirs)),
                "tubes_py_largest_difference": float(
                    np.abs(via.astype(np.float64) - theirs.astype(np.float64)).max()
                ),
                "plain_largest_difference": float(
                    np.abs(plain - theirs.astype(np.float64)).max()
                ),
                "pixels": int(theirs.size),
                "label_mean": float(theirs.mean()),
                "dtypes": [str(via.dtype), str(theirs.dtype)],
            }
            if name == "still":
                one = tb.slab_cover(cover, scene, slab)
                entry["fine_cover_is_scene_slab_lumen"] = bool(
                    np.array_equal(one, scene.slabs[slab].lumen)
                )
                k = grid.k_top + np.arange(grid.cells)
                of_slab = scene.slabs[slab]
                holds = (of_slab.first[None] <= k[:, None, None]) & (
                    k[:, None, None] < of_slab.end[None]
                )
                m, n = int(grid.margin_px), int(grid.a_scans)
                of_field = cover[:, m : m + F * n, m : m + F * n].astype(np.float64)
                mean_first = (
                    of_field.reshape(len(cover), n, F, n, F).mean(axis=(2, 4)) / 255.0
                )
                coarse = np.where(holds, mean_first, 0.0).max(axis=0)
                short = theirs.astype(np.float64) - coarse
                entry["a_scan_means_first"] = {
                    "never_above_the_label": bool((short > -1e-6).all()),
                    "mean_shortfall": float(short.mean()),
                    "largest_shortfall": float(short.max()),
                    "pixels_that_differ_by_more_than_0p01": int((short > 0.01).sum()),
                }
            found["slabs"][f"{name}:{slab}"] = entry
            print(eye, preset, name, slab, json.dumps(entry), flush=True)
    found["seconds"] = round(time.time() - start, 1)
    return found


if __name__ == "__main__":
    out = sys.argv[1]
    results: dict[str, Any] = {"script": "check/label_check.py", "runs": []}
    for eye in (int(e) for e in sys.argv[2:]):
        for preset in PRESETS:
            results["runs"].append(check(eye, preset))
            json.dump(results, open(out, "w"), indent=1)
