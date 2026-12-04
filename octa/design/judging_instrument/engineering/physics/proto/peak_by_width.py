"""Peak grey of vessel ridges against their apparent width, relative to the plateau of wide
vessels: on real exports and on the rendered pictures of the build.

    python -I peak_by_width.py BUILD_DIR      (writes BUILD_DIR/peak_by_width.json)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

import measure
import realdata

CLASSES = [(15, 22), (22, 30), (30, 45), (45, 70), (70, 200)]


def collect(pictures: list[tuple[np.ndarray, np.ndarray | None, float]]) -> dict:
    rows = []
    for img, valid, um in pictures:
        core = measure.avascular_core(img, um, valid)
        floor = measure.background(img, core["mask"]).get("mean", 0.0)
        plateau = measure.vessel_plateau(img, um, valid)["plateau"]
        for ridge in measure.ridge_profiles(img, um, valid, floor=floor, plateau=plateau):
            rows.append((ridge["fwhm_um"], ridge["peak"] / plateau))
    rows = np.array(rows)
    out = {}
    for lo, hi in CLASSES:
        pick = (rows[:, 0] >= lo) & (rows[:, 0] < hi)
        out[f"{lo}-{hi}"] = {"n": int(pick.sum()), "median": float(np.median(rows[pick, 1])) if pick.sum() > 4 else None}
    return out


def main() -> None:
    build = Path(sys.argv[1])
    sets = {
        "angiovue_3mm": (realdata.rose1("SVC"), 3000 / 304),
        "angiovue_6mm_hd": (realdata.edmond("Superficial")[:40], 15.0),
        "triton_3mm": (realdata.octagon(3, "superf"), 3000 / 320),
        "triton_6mm": (realdata.octagon(6, "superf"), 6000 / 320),
        "plex_3mm": (realdata.aroma(3, "superficial")[:40], 10.0),
        "plex_6mm": (realdata.aroma(6, "superficial")[:30], 12.0),
    }
    out = {}
    for name, (records, um) in sets.items():
        real = [(*realdata.picture(record), record["um"]) for record in records]
        sim = [(np.asarray(Image.open(path), dtype=float), None, um) for path in sorted((build / "pictures" / name).glob("*_superficial.png"))]
        out[name] = {"real": collect(real), "rendered": collect(sim), "real_pictures": len(real), "rendered_pictures": len(sim)}
        print(name, {k: (v["real"] if False else None) for k, v in {}.items()}, flush=True)
        print("  real    ", {k: v["median"] and round(v["median"], 2) for k, v in out[name]["real"].items()})
        print("  rendered", {k: v["median"] and round(v["median"], 2) for k, v in out[name]["rendered"].items()})
    (build / "peak_by_width.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
