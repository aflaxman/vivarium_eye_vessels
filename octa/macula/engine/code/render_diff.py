"""How much of a fundus drawing changes under a variant: the drawings that the two reports measured (the same
seed in the same frame, by the same labeller: renders/<seed>_as_<frame>.png, a quarter of the photograph's
resolution, 20.8 um per pixel), compared pixel by pixel.

    py.sh code/render_diff.py work/reports/base work/reports/VARIANT   -> work/render_diff__VARIANT.json

Per eye and by distance from the fovea of the frame: vessel pixels of the unchanged eye, vessel pixels of the
variant, and the vessel pixels of either drawing that have no vessel pixel of the other within TOLERANCE_PX
(2 px, 42 um), as a share of the vessel pixels of the unchanged eye there. The tolerance is needed because the
labeller's hand is drawn again when the list of vessels changes: a stroke wanders by a pixel or so, and without a
tolerance 14 to 26 % of the vessel pixels differ beyond 2.4 mm of the fovea, where the vessels themselves are
the same (first run of this script). What is left beyond 4 mm is the floor of this measure.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.image as mi
import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent.parent
FRAMES = json.loads((HERE / "src/vivarium_eye_vessels/vnv/data/hrf_frames.json").read_text())["frames"]
UM_PER_PX = 5.2 * 4.0
ZONES = (("within 1.5 mm", 0.0, 1.5), ("1.5 to 2.4 mm", 1.5, 2.4), ("2.4 to 4 mm", 2.4, 4.0), ("beyond 4 mm", 4.0, 1e9))
TOLERANCE_PX = 2


def main() -> None:
    base, variant = Path(sys.argv[1]), Path(sys.argv[2])
    out = {}
    for path in sorted((base / "renders").glob("seed*_as_*.png")):
        other = variant / "renders" / path.name
        if not other.exists():
            continue
        name, frame = path.stem.split("_as_")
        a, b = mi.imread(path), mi.imread(other)
        a, b = (a < 0.25), (b < 0.25)
        near_a = ndimage.binary_dilation(a, iterations=TOLERANCE_PX)
        near_b = ndimage.binary_dilation(b, iterations=TOLERANCE_PX)
        lone = (a & ~near_b) | (b & ~near_a)
        info = FRAMES[frame]
        yy, xx = np.indices(a.shape)
        dist = np.hypot(xx - info["fovea_x"] / 4.0, yy - info["fovea_y"] / 4.0) * UM_PER_PX / 1000.0
        out[name] = {}
        for zone, lo, hi in ZONES:
            sel = (dist >= lo) & (dist < hi)
            na, nb, nx = int((a & sel).sum()), int((b & sel).sum()), int((lone & sel).sum())
            out[name][zone] = dict(vessel_px_unchanged=na, vessel_px_variant=nb, differ_px=nx, differ_share=nx / max(na, 1))
    (HERE / "work" / f"render_diff__{variant.name}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"drawings of {variant.name} against {base.name}: vessel pixels of one drawing with no vessel pixel of the other within 2 px, over the vessel pixels of the unchanged drawing")
    print("| eye | " + " | ".join(z for z, _, _ in ZONES) + " |")
    print("|---|" + "---|" * len(ZONES))
    for name, zones in out.items():
        print(f"| {name} | " + " | ".join(f"{zones[z]['differ_share']:.3f} ({zones[z]['vessel_px_unchanged']} -> {zones[z]['vessel_px_variant']} px)" for z, _, _ in ZONES) + " |")
    print("| mean | " + " | ".join(f"{np.mean([zones[z]['differ_share'] for zones in out.values()]):.3f}" for z, _, _ in ZONES) + " |")


if __name__ == "__main__":
    main()
