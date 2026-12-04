"""Lumen to signal on the stand-in: brightness of vessels of known lumen and by apparent width.

    python -I fit_law.py PRESET "key=value key=value" ["key=value ..." ...]

For each set of overrides: white level refitted on V, then peak over V by lumen (known from the
network) and by apparent width (as measured on real pictures), thin width and edge of wide vessels.
"""
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import fit_show
import fitlib
import instrument as oi
import summarise
import truthwidths


def main() -> None:
    name = sys.argv[1]
    real = fitlib.real_summary()["images"][fit_show.REAL[name]["superficial"]]
    labels = ["V", "width.thin_median", "width.thin_p10", "width.wide_edge", "vessel.cv", "peak.14-18", "peak.18-22", "peak.22-26", "peak.26-32", "peak.32-40", "peak.40-50", "peak.50-65"]
    print(f"{'real':40s}" + " ".join(f"{real[l]['median']:6.2f}" for l in labels))
    for overrides in sys.argv[2:]:
        preset = fit_show.apply(oi.PRESETS[name], overrides.split())
        for _ in range(2):  # white level on V
            data = fitlib.records(preset, seeds=(1,), slabs=("superficial",), widths=False)
            v = np.median([r["background"]["V"] for r in data["images"]])
            d = preset.display["superficial"]
            preset = replace(preset, display={**preset.display, "superficial": replace(d, white=float(d.white * v / real["V"]["median"]))})
        data = fitlib.records(preset, seeds=(1, 2), slabs=("superficial",), widths=True)
        s = list(summarise.summarise(data)["images"].values())[0]
        print(f"{overrides[:40]:40s}" + " ".join(f"{s[l]['median']:6.2f}" if s[l]["n"] else "     -" for l in labels))
        known = {}
        for eye in ("eye2001_3mm", "eye2003_3mm"):
            scene = fitlib.scene_for(eye, preset)
            k = truthwidths.known_lumen_widths(scene, oi.render(scene, seed=1, slabs=("superficial",)), "superficial")
            for b, e in k["bins"].items():
                known.setdefault(b, []).append((e["peak_over_V"], e["fwhm_um"], e["widening_steepest_um"], e["n"]))
        print("      by lumen (um): " + "; ".join(f"{b}: peak {np.mean([x[0] for x in v]):.2f} fwhm {np.mean([x[1] for x in v]):.1f} wid {np.mean([x[2] for x in v]):+.1f} n {sum(x[3] for x in v)}" for b, v in known.items()))


if __name__ == "__main__":
    main()
