"""What rule 2.2 gives for the nerve fibre bed in a macular field by the PACKAGE's layer model (the repository's
retina/layers.py, the port of the specification's section 2 with the specification's traits), over eyes that are not grown.

    PYTHONPATH=<repository>/src python jm_expect_package.py OUT.json FIRST_SEED COUNT

Layers.of_seed(seed).bed_length(0, x, y) where bed_present(0, x, y), mean over the region; grid of 20 um. The judge's own
script; it reads nothing of a builder and nothing of the prototypes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import layers as PL


def regions(x, y):
    r, theta = np.hypot(x, y), np.arctan2(y, x)
    ring = (r >= 0.5) & (r < 1.4)
    return {"field proper (3 mm)": (np.abs(x) <= 1.5) & (np.abs(y) <= 1.5), "ring 0.5 to 1.4 mm": ring,
            "ring, nasal": ring & (np.abs(theta) < np.pi / 4), "ring, temporal": ring & (np.abs(theta) > 3 * np.pi / 4),
            "ring, superior": ring & (theta >= np.pi / 4) & (theta <= 3 * np.pi / 4), "ring, inferior": ring & (theta <= -np.pi / 4) & (theta >= -3 * np.pi / 4),
            "window 1 x 1 mm at (2, 0)": (np.abs(x - 2.0) <= 0.5) & (np.abs(y) <= 0.5)}


def main() -> None:
    out_path, first, count = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    x, y = (v.ravel() for v in np.meshgrid(np.arange(-1.5 + 0.01, 2.5, 0.02), np.arange(-1.5 + 0.01, 1.5, 0.02)))
    reg = regions(x, y)
    rows = []
    for seed in range(first, first + count):
        lay = PL.Layers.of_seed(seed)
        present = np.asarray(lay.bed_present(0, x, y), bool)
        length = np.where(present, lay.bed_length(0, x, y), 0.0)
        nfl = 1e3 * np.asarray(lay.thickness(x, y)["nfl"])
        row = {"seed": seed, "nfl_scale": float(lay.traits["nfl_scale"]), "density": float(lay.traits["density"]), "density_bed_0": float(lay.traits["density_bed_0"])}
        for name, m in reg.items():
            row[name] = float(length[m].mean())
            row["thickness_um " + name] = float(nfl[m].mean())
        rows.append(row)
        if len(rows) % 20 == 0:
            print(len(rows), "eyes", flush=True)
    summary = {}
    for name in reg:
        v = np.array([r[name] for r in rows])
        t = np.array([r["thickness_um " + name] for r in rows])
        summary[name] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "5 %": float(np.quantile(v, 0.05)), "median": float(np.median(v)), "95 %": float(np.quantile(v, 0.95)),
                         "thickness_um mean": float(t.mean()), "thickness_um sd": float(t.std(ddof=1))}
    out_path.write_text(json.dumps({"what": "rule 2.2, bed 0, by the package's layer model (Layers.of_seed), eyes not grown", "seeds": [first, first + count - 1], "summary": summary, "eyes": rows}, indent=1) + "\n")
    for name, s in summary.items():
        print(f"{name}: {s['mean']:.2f} +- {s['sd']:.2f} (5 % {s['5 %']:.2f}, median {s['median']:.2f}, 95 % {s['95 %']:.2f}); thickness {s['thickness_um mean']:.1f} +- {s['thickness_um sd']:.1f} um")


if __name__ == "__main__":
    main()
