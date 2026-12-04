"""Grain of wide vessels: autocorrelation of the grey inside their cores at 1 and 2 pixels.

    python -I vessel_grain.py BUILD_DIR      (writes BUILD_DIR/vessel_grain.json; real and rendered)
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


def grain(img: np.ndarray, um: float, valid: np.ndarray | None) -> dict | None:
    plateau = measure.vessel_plateau(img, um, valid)
    mask = plateau["mask"]
    if mask.sum() < 200:
        return None
    out = {"spread_rel": plateau.get("spread", float("nan")) / plateau["plateau"]}
    for name, (dy, dx) in {"x1": (0, 1), "y1": (1, 0), "x2": (0, 2), "y2": (2, 0)}.items():
        out[name] = measure._masked_autocorrelation(img.astype(float), mask, dy, dx)
    out["lag1"] = 0.5 * (out["x1"] + out["y1"])
    out["lag2"] = 0.5 * (out["x2"] + out["y2"])
    return out


def median(rows: list[dict]) -> dict:
    return {key: float(np.nanmedian([r[key] for r in rows])) for key in rows[0]} | {"pictures": len(rows)}


def main() -> None:
    build = Path(sys.argv[1])
    sets = {
        "angiovue_3mm": realdata.rose1("SVC"),
        "angiovue_6mm_hd": realdata.edmond("Superficial"),
        "triton_3mm": realdata.octagon(3, "superf"),
        "triton_6mm": realdata.octagon(6, "superf"),
        "plex_3mm": realdata.aroma(3, "superficial"),
        "plex_6mm": realdata.aroma(6, "superficial"),
    }
    out = {}
    for name, records in sets.items():
        real = []
        for record in records:
            img, valid = realdata.picture(record)
            found = grain(img, record["um"], valid)
            if found:
                real.append(found)
        um = records[0]["um"]
        sim = [g for g in (grain(np.asarray(Image.open(p), dtype=float), um, None) for p in sorted((build / "pictures" / name).glob("*_superficial.png"))) if g]
        out[name] = {"real": median(real), "rendered": median(sim) if sim else None}
        print(name, "real", {k: round(v, 3) for k, v in out[name]["real"].items()}, "| rendered", out[name]["rendered"] and {k: round(v, 3) for k, v in out[name]["rendered"].items()})
    (build / "vessel_grain.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
