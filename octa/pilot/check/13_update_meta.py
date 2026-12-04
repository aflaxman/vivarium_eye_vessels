"""After the fix of the line labels: the numbers in meta.json that describe labels/thin are measured
again on the stored files, and the change is noted in the file.

    /opt/vev/bin/python -I -B 13_update_meta.py

meta.json of a set holds, beside the keys the harness requires (which are not touched), free keys of
the colleague, among them "label_fraction_mean". Its entries that come from labels/thin are replaced
by what the files now hold, computed as code/05_finish_sets.py computes them (mean over the 128
pictures; thick or thin: the union; deep lines grown with a 3 x 3 square). A key "changed_by_check"
says what was changed and when. The file as it was is kept under out/before_fix/meta/<set>.json.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import checklib as cl  # noqa: E402

NOTE = ("3 December 2026, check of the sets (pilot/check.md): the lines of labels/thin were thinned to one pixel "
        "(skimage skeletonize; code/label_rules.draw_lines changed alike). Nothing else in the set was changed. "
        "The entries of label_fraction_mean that come from labels/thin were measured again.")


def main() -> None:
    keep = cl.OUT / "before_fix" / "meta"
    keep.mkdir(parents=True, exist_ok=True)
    for name in cl.set_names():
        path = cl.SETS / name / "meta.json"
        if not (keep / f"{name}.json").exists():
            shutil.copyfile(path, keep / f"{name}.json")
        meta = json.loads((keep / f"{name}.json").read_text())  # always from the file as it was
        old = dict(meta["label_fraction_mean"])
        rows: dict[str, list[float]] = {}
        for sample in cl.ids(name):
            lines = cl.label(name, "thin", sample)
            if name.endswith("_svc"):
                thick = cl.label(name, "thick", sample)
                values = dict(thin=lines.mean(), thick_or_thin=(thick | lines).mean(), thin_off_thick=(lines & ~thick).mean(),
                              thin_mm_per_mm2=cl.mm_per_mm2(cl.line_length_px(lines), lines.size),
                              thin_off_thick_mm_per_mm2=cl.mm_per_mm2(cl.line_length_px(lines & ~thick), lines.size))
            else:
                grown = ndimage.binary_dilation(lines, structure=np.ones((3, 3), bool))
                values = dict(deep_thin=lines.mean(), deep_thin_grown=grown.mean(), deep_thin_mm_per_mm2=cl.mm_per_mm2(cl.line_length_px(lines), lines.size))
            for k, v in values.items():
                rows.setdefault(k, []).append(float(v))
        for k, v in rows.items():
            if k not in meta["label_fraction_mean"]:
                raise SystemExit(f"{name}: meta.json has no entry {k}")
            meta["label_fraction_mean"][k] = round(float(np.mean(v)), 4)
        meta["changed_by_check"] = NOTE
        cl.write_json(path, meta)
        print(f"{name:26s} " + ", ".join(f"{k} {old[k]} -> {meta['label_fraction_mean'][k]}" for k in rows), flush=True)


if __name__ == "__main__":
    main()
