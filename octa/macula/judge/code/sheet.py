"""The sheet to look at: real OCTAGON pictures (Topcon Triton, 3 x 3 mm, superficial slab) beside eye 6001 as
specified, dissolve and branches under the experiment's chain (Triton preset, form VL, acquisition seed 1):
the 3 mm field and the middle 1.2 mm.

    harness/py.sh code/sheet.py            -> sheets/look_eye6001_triton.png, sheets/look_eye6001_triton_middle.png, out/sheet.json

No ROSE picture is opened. Two real eyes are shown: the one whose avascular zone is nearest in area to that of the
simulated eye (as the harness measured both), and the one whose closed share at equal length of line is nearest to
the median of the 36 eyes. OCTAGON: VARPA group (Diaz et al.), CC BY-NC 4.0; shown here for research, not for the package.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

J = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(J / "harness"))
import mh_paths as P  # noqa: E402

DEVICE = "triton_3mm"


def main() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rd, tm = P.colleague("realdata"), P.colleague("tables_m")
    records = [json.loads(line) for line in P.REAL_RECORDS[DEVICE].read_text().splitlines()]
    rows = {r["key"]: r for r in records if r.get("slab") == "superficial" and r.get("tile") is None}
    sim = json.loads((J / "out" / "spec_6001.json").read_text())["pictures"]["devices"][DEVICE]["VL"][0]
    zone_sim = sim["zone_area_mm2"]
    closed = {k: tm.value(r, ("at_length", 15.0, "cc_closed")) for k, r in rows.items()}
    median = float(np.median([v for v in closed.values() if v is not None]))
    by_zone = min(rows, key=lambda k: abs(rows[k]["zone_area_mm2"] - zone_sim))
    by_closed = min((k for k in rows if closed[k] is not None and k != by_zone), key=lambda k: abs(closed[k] - median))
    paths = {item["key"]: item["slabs"]["superficial"] for item in rd.scans(DEVICE)}
    panels = []
    for key, why in ((by_zone, "zone nearest in area to the simulated eye's"), (by_closed, "closed share nearest to the real median")):
        img = rd.read_grey(paths[key])
        panels.append((f"REAL: OCTAGON {key}\n({why}; zone {rows[key]['zone_area_mm2']:.2f} mm2, closed share {closed[key]:.3f})", np.asarray(img), (rows[key]["zone_row"], rows[key]["zone_col"])))
    record = {"real eyes shown": {by_zone: "zone area", by_closed: "closed share"}, "zone area of the simulated eye (mm2)": zone_sim, "real median of the closed share at equal length": median}
    for design, title in (("spec", "AS SPECIFIED (every row of the node table)"), ("dissolve", "DISSOLVE"), ("branches", "BRANCHES")):
        res = json.loads((J / "out" / f"{design}_6001.json").read_text())["pictures"]["devices"][DEVICE]["VL"][0]
        img = np.asarray(Image.open(J / "out" / "pictures" / f"{design}_eye6001__as_it_is__{DEVICE}__VL__cv0.35__b0.5__s1.png"))
        panels.append((f"{title}\neye 6001, chain, Triton preset, form VL (zone {res['zone_area_mm2']:.2f} mm2, closed share {res['rows']['closed share at the cut that leaves 15 mm/mm2 of line']:.3f})", img, None))
    um = rd.UM[DEVICE]
    half = int(round(600.0 / um))
    for name, crop in (("look_eye6001_triton", False), ("look_eye6001_triton_middle", True)):
        fig, axes = plt.subplots(1, len(panels), figsize=(5.0 * len(panels), 5.6), dpi=130)
        for ax, (title, img, centre) in zip(axes, panels):
            if crop:
                r0, c0 = (int(round(centre[0])), int(round(centre[1]))) if centre is not None else (img.shape[0] // 2, img.shape[1] // 2)
                r0, c0 = min(max(r0, half), img.shape[0] - half), min(max(c0, half), img.shape[1] - half)
                img = img[r0 - half : r0 + half, c0 - half : c0 + half]
            ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="lanczos")
            ax.set_title(title, fontsize=7.5)
            ax.set_xticks([]), ax.set_yticks([])
        fig.suptitle(("The middle 1.2 mm about the centre of the zone" if crop else "The 3 x 3 mm field") + ": superficial slab, Topcon Triton. Real: OCTAGON (VARPA group, CC BY-NC 4.0). Simulated: the chain of the continuity experiment, form VL.", fontsize=9)
        fig.tight_layout()
        fig.savefig(J / "sheets" / f"{name}.png")
        plt.close(fig)
    # one sheet with both rows
    fig, axes = plt.subplots(2, len(panels), figsize=(4.4 * len(panels), 9.6), dpi=120)
    for row, crop in enumerate((False, True)):
        for ax, (title, img, centre) in zip(axes[row], panels):
            if crop:
                r0, c0 = (int(round(centre[0])), int(round(centre[1]))) if centre is not None else (img.shape[0] // 2, img.shape[1] // 2)
                r0, c0 = min(max(r0, half), img.shape[0] - half), min(max(c0, half), img.shape[1] - half)
                img = img[r0 - half : r0 + half, c0 - half : c0 + half]
            ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="lanczos")
            ax.set_title(title if row == 0 else "the middle 1.2 mm", fontsize=7)
            ax.set_xticks([]), ax.set_yticks([])
    fig.suptitle("Superficial slab, Topcon Triton 3 x 3 mm. Real: OCTAGON (VARPA group, CC BY-NC 4.0). Simulated: eye 6001 under the chain of the continuity experiment, form VL, one acquisition.", fontsize=9)
    fig.tight_layout()
    fig.savefig(J / "sheets" / "look_eye6001_triton_both.png")
    (J / "out" / "sheet.json").write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
