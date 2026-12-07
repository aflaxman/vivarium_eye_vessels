"""Run the lines of code that the specification gives for the README on a planted data set.

No instrument and no eye: the files are made here by plain arithmetic in the frame of the eye
and, for a left eye, flipped as the specification says. The lines must find the voxel of every
planted node in both.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

A, CELLS, FIRST, PITCH_UM = 8, 64, -4, 10.0
FIELD_MM = A * PITCH_UM / 1000.0
CENTRE = (1.0, -0.5)


def planted(out: Path, left: bool, seed: int) -> dict[str, object]:
    rng = np.random.default_rng(seed)
    n = 200
    x = CENTRE[0] - FIELD_MM / 2 + rng.random(n) * FIELD_MM
    y = CENTRE[1] - FIELD_MM / 2 + rng.random(n) * FIELD_MM
    depth = (FIRST * 5 + rng.random(n) * CELLS * 5) / 1000.0
    column = np.floor((x - (CENTRE[0] - FIELD_MM / 2)) * 1000.0 / PITCH_UM).astype(int)
    row = np.floor(((CENTRE[1] + FIELD_MM / 2) - y) * 1000.0 / PITCH_UM).astype(int)
    cell = np.floor(depth * 1000.0 / 5.0).astype(int) - FIRST
    shape = (CELLS, A, A)
    piece = np.full(shape, -1, np.int32)
    piece[cell, row, column] = np.arange(n)
    lumen = np.where(piece >= 0, 20480, 0).astype(np.uint16)
    kind = np.where(piece >= 0, 3, 0).astype(np.uint8)
    cover = rng.integers(0, 256, (CELLS, 4 * A, 4 * A)).astype(np.uint8)
    first = rng.integers(0, 10, (A, A)).astype(np.int16)
    end = (first + rng.integers(1, 30, (A, A))).astype(np.int16)
    shown = rng.random(shape) < 0.5
    step = np.array([0.005, -PITCH_UM / 1000.0, PITCH_UM / 1000.0])
    origin = np.array(
        [
            (FIRST + 0.5) * 0.005,
            CENTRE[1] + FIELD_MM / 2 - 0.5 * PITCH_UM / 1000.0,
            CENTRE[0] - FIELD_MM / 2 + 0.5 * PITCH_UM / 1000.0,
        ]
    )
    if left:
        piece, lumen, kind, cover, first, end, shown = (
            np.ascontiguousarray(v[..., ::-1])
            for v in (piece, lumen, kind, cover, first, end, shown)
        )
        origin[2] = CENTRE[0] + FIELD_MM / 2 - 0.5 * PITCH_UM / 1000.0
        step[2] = -step[2]
        column = A - 1 - column
    arrays = {
        "lumen": lumen,
        "vessel": (lumen >= 10240).astype(np.uint8),
        "piece": piece,
        "kind": kind,
        "origin_mm": origin,
        "step_mm": step,
        "first_cell": np.ascontiguousarray(np.int64(FIRST)),
        "lines": np.ascontiguousarray(np.int64(4)),
    }
    for folder in ("truth", "cells", "shown", "networks"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "truth" / "s.npz", **arrays)
    np.savez_compressed(
        out / "cells" / "s.npz", cover=cover, slab_first_superficial=first, slab_end_superficial=end
    )
    np.savez_compressed(out / "shown" / "s_s000.npz", shown=shown.astype(np.uint8))
    pd.DataFrame({"x": x, "y": y, "depth": depth}).to_parquet(out / "networks" / "s_nodes.parquet")
    pd.DataFrame({"strand": np.arange(n)}).to_parquet(out / "networks" / "s_segments.parquet")
    digest = hashlib.sha256()
    for name in sorted(arrays):
        array = np.ascontiguousarray(arrays[name])
        digest.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
        digest.update(array.tobytes())
    pd.DataFrame({"scene": ["s"], "truth_sha256": [digest.hexdigest()]}).to_parquet(
        out / "scenes.parquet"
    )
    pd.DataFrame({"id": ["s_s000"], "scene": ["s"]}).to_parquet(out / "scans.parquet")
    return {"cell": cell, "row": row, "column": column, "cover": cover, "first": first, "end": end}


def main() -> None:
    here = Path(__file__).resolve().parent
    lines = (here / "readme_lines.py").read_text()
    result: dict[str, object] = {"small_array_shape": list(np.ascontiguousarray(np.int64(3)).shape)}
    for left in (False, True):
        out = here / ("planted_left" if left else "planted_right")
        want = planted(out, left, seed=7)
        os.chdir(out)
        names: dict[str, object] = {}
        exec(compile(lines, "readme_lines.py", "exec"), names)
        voxels = names["voxels"]
        found = bool(
            (voxels[:, 0] == want["cell"]).all()
            and (voxels[:, 1] == want["row"]).all()
            and (voxels[:, 2] == want["column"]).all()
        )
        piece = names["piece"]
        own = bool((piece[voxels[:, 0], voxels[:, 1], voxels[:, 2]] >= 0).all())
        cover, first, end = want["cover"], want["first"], want["end"]
        plain = np.zeros((A, A), np.float32)
        for r in range(A):
            for c in range(A):
                block = cover[first[r, c] : end[r, c], 4 * r : 4 * r + 4, 4 * c : 4 * c + 4]
                top = block.max(axis=0).astype(np.float32) / np.float32(255)
                plain[r, c] = top.mean()
        back = names["origin"] + voxels[0] * names["step"]
        result["left" if left else "right"] = {
            "every_node_in_its_planted_voxel": found,
            "every_node_in_a_voxel_with_a_piece": own,
            "label_largest_difference_from_a_plain_loop": float(np.abs(names["label"] - plain).max()),
            "label_dtype": str(names["label"].dtype),
            "cover_a_scans_dtype_and_max": [str(names["cover_a_scans"].dtype), int(names["cover_a_scans"].max())],
            "digest_same": bool(names["same"]),
            "strand_of_first_node": int(names["strand"][tuple(voxels[0])]),
            "centre_of_its_voxel_within_half_a_step": bool(
                (np.abs(back - names["places"][0]) <= np.abs(names["step"]) / 2 + 1e-12).all()
            ),
            "step_mm": [float(v) for v in names["step"]],
        }
    (here / "check_readme_lines.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    sys.exit(main())
