"""The one change this check makes to the sets: the lines of labels/thin are thinned to one pixel.

    /opt/vev/bin/python -I -B 11_fix_thin_lines.py

Fault (demonstrated by 04_policies.py and 04b_ring_cover.py): the pilot's drawer of centre lines
(code/label_rules.py, draw_lines) joins every segment of a vessel with its own line; where segments meet
at a corner or two vessels run side by side the result is not one pixel wide. Thinning removed 10 to
15 % of the line pixels of a superficial label and 14 to 23 % of a deep one; of the real ROSE-1 lines it
removes 0.0 %, of the harness's own baseline sets (kreitner2024, null_curves) 2 %. The layout of the
harness asks for "centre lines, one pixel wide".

Fix: draw_lines now ends with skimage's skeletonize (the function the harness's own sets are made
with). This script brings the stored labels to what the changed code writes: for every labels/thin
file the label is put back into the orientation in which it was drawn (even seeds were mirrored after
drawing), skeletonized, mirrored again and written as before (8-bit grey PNG, 0 and 255).
12_reproduce_6001.py shows on the eye whose networks were kept that the changed code gives these files.

The files as they were are kept under check/out/thin_before_fix/<set>/ (copied before anything is
written; an existing copy is never overwritten), and the script always works from those copies, so it
can be run again and gives the same files. Nothing else in a set is touched.
Writes out/fix_thin.json: per set, pixels before and after, and that no pixel was added and no line
was broken (same number of connected pieces).
"""

from __future__ import annotations

import hashlib
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402
from skimage.morphology import skeletonize, thin  # noqa: E402

import checklib as cl  # noqa: E402

BEFORE = cl.OUT / "thin_before_fix"
EIGHT = np.ones((3, 3), int)


def save_mask(path: Path, mask: np.ndarray) -> None:
    tmp = path.with_name(path.name + ".tmp")
    Image.fromarray(mask.astype(np.uint8) * 255).save(tmp, format="PNG", optimize=True)
    os.replace(tmp, path)


def main() -> None:
    result = {}
    for name in cl.set_names():
        folder = cl.SETS / name / "labels" / "thin"
        keep = BEFORE / name
        keep.mkdir(parents=True, exist_ok=True)
        before = after = added = pieces_before = pieces_after = left_for_thin = 0
        changed = 0
        digest = hashlib.sha256()
        fixed_of = {}
        for sample in cl.ids(name):  # first pass: nothing is written
            stored = folder / f"{sample}.png"
            copy = keep / f"{sample}.png"
            if not copy.exists():
                shutil.copyfile(stored, copy.with_name(copy.name + ".tmp"))
                os.replace(copy.with_name(copy.name + ".tmp"), copy)
            digest.update(copy.read_bytes())
            original = np.asarray(Image.open(copy).convert("L")) > 127
            mirrored = cl.seed_of(sample) % 2 == 0
            drawn = original[:, ::-1] if mirrored else original
            fixed = skeletonize(drawn)
            fixed = np.ascontiguousarray(fixed[:, ::-1]) if mirrored else fixed
            added += int((fixed & ~original).sum())
            before += int(original.sum())
            after += int(fixed.sum())
            pieces_before += ndimage.label(original, structure=EIGHT)[1]
            pieces_after += ndimage.label(fixed, structure=EIGHT)[1]
            left_for_thin += int(fixed.sum() - thin(fixed).sum())
            changed += int(not np.array_equal(fixed, original))
            fixed_of[sample] = fixed
        if added or pieces_before != pieces_after:
            raise SystemExit(f"{name}: the fix would add pixels ({added}) or change the number of connected pieces ({pieces_before} -> {pieces_after}); nothing written for this set")
        for sample, fixed in fixed_of.items():  # second pass: the set's labels/thin are written
            save_mask(folder / f"{sample}.png", fixed)
        result[name] = dict(files=len(cl.ids(name)), files_changed=changed, pixels_before=before, pixels_after=after, removed_share=1 - after / before if before else 0.0,
                            pixels_added=added, pieces_before=pieces_before, pieces_after=pieces_after,
                            still_removed_by_thinning=left_for_thin / after if after else 0.0, sha256_of_files_before=digest.hexdigest())
        r = result[name]
        print(f"{name:26s} files changed {changed:3d} of {r['files']}; line pixels {before} -> {after} (-{100 * r['removed_share']:.1f} %); pixels added {added}; "
              f"connected pieces {pieces_before} -> {pieces_after}; thinning would still remove {100 * r['still_removed_by_thinning']:.1f} %", flush=True)
    cl.write_json(cl.OUT / "fix_thin.json", result)


if __name__ == "__main__":
    main()
