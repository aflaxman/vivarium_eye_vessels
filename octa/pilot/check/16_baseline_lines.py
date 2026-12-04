"""How thin are the line labels of the harness's own baseline sets, by the measure used for the pilot's?

    /opt/vev/bin/python -I -B 16_baseline_lines.py

Reads (reads only) the first 20 files of labels/thin of eval/simsets/kreitner2024 and of
eval/simsets/null_curves and measures what 04_policies.py measures on the pilot's and on the real
lines: the share of the line pixels that skimage.morphology.thin removes, and the share that
skimage.morphology.skeletonize removes (the function these sets, and since the mend the pilot's
labels, are made with). Writes out/baseline_lines.json.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from skimage.morphology import skeletonize, thin  # noqa: E402

import checklib as cl  # noqa: E402

result = {}
for name in ("kreitner2024", "null_curves"):
    folder = cl.OCTA / "eval" / "simsets" / name / "labels" / "thin"
    files = sorted(folder.glob("*.png"))[:20]
    by_thin, by_skeletonize = [], []
    for path in files:
        lines = np.asarray(Image.open(path).convert("L")) > 127
        if lines.sum() == 0:
            continue
        by_thin.append(1.0 - thin(lines).sum() / lines.sum())
        by_skeletonize.append(1.0 - skeletonize(lines).sum() / lines.sum())
    result[name] = dict(files=len(by_thin), removed_by_thin_mean=float(np.mean(by_thin)), removed_by_thin_min=float(np.min(by_thin)), removed_by_thin_max=float(np.max(by_thin)),
                        removed_by_skeletonize_mean=float(np.mean(by_skeletonize)))
    print(f"{name}: {len(by_thin)} files; thin removes {100 * np.mean(by_thin):.1f} % of the line pixels ({100 * np.min(by_thin):.1f} to {100 * np.max(by_thin):.1f}); "
          f"skeletonize removes {100 * np.mean(by_skeletonize):.2f} %")

# the pilot's lines by the second measure, three pictures of each of four sets, for comparison
for name in ("mesh_physics_svc", "mesh_export_svc", "mesh_physics_dvc", "growth_export_dvc"):
    values = []
    for sample in cl.ids(name)[:12]:
        lines = cl.label(name, "thin", sample)
        values.append((1.0 - thin(lines).sum() / lines.sum(), 1.0 - skeletonize(lines).sum() / lines.sum()))
    values = np.array(values)
    result[name] = dict(files=len(values), removed_by_thin_mean=float(values[:, 0].mean()), removed_by_skeletonize_mean=float(values[:, 1].mean()))
    print(f"{name}: first 12 files; thin removes {100 * values[:, 0].mean():.1f} %; skeletonize removes {100 * values[:, 1].mean():.2f} %")
cl.write_json(cl.OUT / "baseline_lines.json", result)
