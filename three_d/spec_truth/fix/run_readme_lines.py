"""Run the mended lines of section 7.5 as they are written, on the files that the draft's
writer made in the form of the text for two prototype eyes (read only; the two tables
are copied with the columns that the mends add), and count what the old lines did."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

form, work, lines, out = (Path(p) for p in sys.argv[1:5])
work.mkdir(parents=True, exist_ok=True)
for folder in ("truth", "cells", "networks", "shown"):
    link = work / folder
    if not link.exists():
        os.symlink(form / folder, link)
scenes = pd.read_parquet(form / "scenes.parquet")
scans = pd.read_parquet(form / "scans.parquet")
added = {"scenes": [], "scans": []}
if "a_scans" not in scenes:
    scenes["a_scans"] = [
        int(np.load(form / "truth" / f"{name}.npz")["lumen"].shape[1]) for name in scenes["scene"]
    ]
    added["scenes"].append("a_scans")
if "pixels" not in scenes:
    scenes["pixels"] = scenes["a_scans"]
    added["scenes"].append("pixels")
if "a_scans_displaced" not in scans:
    scans["a_scans_displaced"] = 0
    added["scans"].append("a_scans_displaced")
result: dict[str, object] = {
    "columns_of_scenes": list(scenes.columns),
    "columns_of_scans": list(scans.columns),
    "columns_added_for_the_mends": added,
    "scenes": [],
}
text = lines.read_text()
for first in range(len(scenes)):
    order = list(range(first, len(scenes))) + list(range(first))
    scenes.iloc[order].reset_index(drop=True).to_parquet(work / "scenes.parquet")
    scans.to_parquet(work / "scans.parquet")
    os.chdir(work)
    names: dict[str, object] = {}
    exec(compile(text, str(lines), "exec"), names)
    truth, voxels, in_volume = names["truth"], names["voxels"], names["in_volume"]
    all_voxels = np.floor(
        (names["places"] - names["origin"]) / names["step"] + 0.5
    ).astype(int)
    shape = np.array(truth["lumen"].shape)
    below = (all_voxels < 0).any(axis=1)
    above = (all_voxels >= shape).any(axis=1)
    wrapped = below & ~above & (all_voxels >= -shape).all(axis=1)
    radius = np.zeros(len(names["nodes"]))
    segments = names["segments"]
    np.maximum.at(radius, segments["a"].to_numpy(), segments["radius"].to_numpy())
    np.maximum.at(radius, segments["b"].to_numpy(), segments["radius"].to_numpy())
    centre = truth["centreline"][tuple(voxels.T)]
    widest = np.where(centre >= 0, segments["radius"].to_numpy()[centre], -1.0)
    result["scenes"].append(
        {
            "scene": str(names["scene"]),
            "nodes": int(len(all_voxels)),
            "nodes_in_the_volume": int(in_volume.sum()),
            "nodes_with_an_index_below_0": int(below.sum()),
            "of_them_read_at_a_wrapped_place_by_the_old_line": int(wrapped.sum()),
            "nodes_in_the_volume_whose_voxel_names_a_piece_at_least_as_wide": int(
                (widest >= radius[in_volume]).sum()
            ),
            "vessel_voxels_with_kind_0": int(((names["classes"] == 0) & names["vessel"]).sum()),
            "label_shape": list(names["label"].shape),
            "label_dtype": str(names["label"].dtype),
            "not_shown_voxels": int(names["not_shown"].sum()),
            "same": bool(names["same"]),
            "lumen_mm3": float(names["lumen_mm3"]),
        }
    )
out.write_text(json.dumps(result, indent=1) + "\n")
print(json.dumps(result, indent=1))
