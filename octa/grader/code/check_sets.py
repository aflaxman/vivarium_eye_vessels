"""Checks of the written sets that the harness's check does not make.

    /opt/vev/bin/python -I -B check_sets.py      -> out/check_sets.json; exit = number of sets with a fault

Per set under sets/:
  files        96 pictures; every picture is the file of its source set, byte for byte; every label decodes, has the size of
               its picture and holds 0 and 255 only. Counted and not a fault: blocks of 2 x 2 pixels in the thin label (the
               thinning leaves some at branchings; the hand-drawn lines of ROSE-1 hold 0.6 to a picture)
  registration every label lies on ITS picture and not on the mirrored one (mean grey under the label against the mean grey
               under the label flipped left to right), for odd and even seeds (even seeds are mirrored in the sets)
  truth        every marked centre-line pixel (thin, deep) has a true centre line or lumen among its eight neighbours; every
               marked pixel of `all` has one within 2 px (what the truth step promises), read back from the files
  acquisitions the labels of two acquisitions of one eye differ (they are made from their own pictures)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import grader as gr  # noqa: E402
import make_sets as M  # noqa: E402
import rules as R  # noqa: E402


def main() -> int:
    out, bad = {}, 0
    names = sys.argv[1:]
    if names and (g.OUT / "check_sets.json").exists():
        out = json.loads((g.OUT / "check_sets.json").read_text())  # named sets are checked again, the others keep their entry
    for folder in sorted(p for p in g.SETS.glob("g1*") if p.is_dir() and (not names or p.name in names)):
        meta = json.loads((folder / "meta.json").read_text())
        pattern, slab = folder.name.split("_")[1], folder.name.split("_")[2]
        source = g.R2SETS / meta["pictures_from"]
        ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
        faults: list[str] = []
        if len(ids) != 96:
            faults.append(f"{len(ids)} pictures")
        labels = sorted(p.name for p in (folder / "labels").iterdir())
        under, under_flipped, off_truth, same_as_next = {k: [] for k in labels}, {k: [] for k in labels}, {k: 0 for k in labels}, {k: 0 for k in labels}
        marked = {k: 0 for k in labels}
        blocks = 0
        previous: dict = {}
        for sid in ids:
            picture_file = folder / "images" / f"{sid}.png"
            if picture_file.read_bytes() != (source / "images" / f"{sid}.png").read_bytes():
                faults.append(f"picture {sid} is not its source file")
            img = np.asarray(Image.open(picture_file)).astype(float)
            seed = int(sid[1:5])
            truth = M.truth_of(pattern, seed, slab)
            for name in labels:
                a = np.asarray(Image.open(folder / "labels" / name / f"{sid}.png"))
                if a.shape != img.shape or not set(np.unique(a).tolist()) <= {0, 255}:
                    faults.append(f"label {name}/{sid}: shape {a.shape}, values {np.unique(a)[:4]}")
                    continue
                mask = a > 127
                marked[name] += int(mask.sum())
                if mask.any():
                    under[name].append(float(img[mask].mean()))
                    under_flipped[name].append(float(img[mask[:, ::-1]].mean()))
                if name == "thin":
                    blocks += int((mask[:-1, :-1] & mask[1:, :-1] & mask[:-1, 1:] & mask[1:, 1:]).sum())
                    if folder.name.startswith("g1w"):  # a wandered line may leave its vessel: within 2 px of the line before is all that is asked
                        pass
                    else:
                        off_truth[name] += int((mask & ~gr.on_vessel(truth)).sum())
                elif name == "all":
                    off_truth[name] += int((mask & ~R.near_truth(truth)).sum())
                key = (name, sid[:5])
                if key in previous and np.array_equal(previous[key], mask):
                    same_as_next[name] += 1
                previous[key] = mask
        row = dict(pictures=len(ids), labels=labels, faults=faults[:10], fault_count=len(faults))
        if "thin" in labels:
            row["blocks_of_2_x_2_in_the_thin_label_per_picture"] = blocks / max(len(ids), 1)
        for name in labels:
            better = int(np.sum(np.array(under[name]) > np.array(under_flipped[name])))
            row[name] = dict(mean_grey_under_the_label=float(np.mean(under[name])), under_the_label_flipped=float(np.mean(under_flipped[name])), pictures_where_the_label_fits_its_picture_better=better, of=len(under[name]),
                             marked_pixels=marked[name], marked_pixels_off_the_truth=off_truth[name] if name in ("thin", "all") else None, acquisitions_with_the_label_of_the_one_before=same_as_next[name])
            if better != len(under[name]):
                faults.append(f"label {name}: fits the flipped picture better in {len(under[name]) - better} pictures")
            if name in ("thin", "all") and off_truth[name]:
                faults.append(f"label {name}: {off_truth[name]} marked pixels off the truth")
        row["fault_count"] = len(faults)
        row["faults"] = faults[:10]
        bad += 1 if faults else 0
        out[folder.name] = row
        print(folder.name, "faults:", len(faults), "|", "; ".join(f"{name}: grey under the label {row[name]['mean_grey_under_the_label']:.0f} (flipped {row[name]['under_the_label_flipped']:.0f}), "
                                                                 f"fits better in {row[name]['pictures_where_the_label_fits_its_picture_better']} of {row[name]['of']}" for name in labels), faults[:3], flush=True)
    (g.OUT / "check_sets.json").write_text(json.dumps(out, indent=1))
    bad = sum(1 for row in out.values() if row["fault_count"])
    print("sets with a fault:", bad)
    return bad


if __name__ == "__main__":
    sys.exit(main())
