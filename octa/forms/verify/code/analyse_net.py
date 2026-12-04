"""Round 3's networks under the forms before and the proposed forms, against the real pictures of the device.

    python analyse_net.py DEVICE   -> out/net__DEVICE.md, .json

Real: the fit's rows of stats.measure on the real pictures (OCTAGON: all 36 healthy eyes, fit/out/real__octagon.jsonl;
AngioVue: the 30 scans of the ROSE-1 training folder, restricted/forms/fit/real__rose1.jsonl, means and SDs only).
A cell: mean over the eyes of the network pictures, and its distance from the real mean in SDs between real
pictures.  The continuity statistics are taken at equal length of line (the cut that leaves 15 mm/mm2).
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FORMS = HERE.parents[1]
OCTA = FORMS.parent
REAL = {"triton_3mm": FORMS / "fit" / "out" / "real__octagon.jsonl", "angiovue_3mm": OCTA / "restricted" / "forms" / "fit" / "real__rose1.jsonl"}
STATS = ("ridge_over_V", "ridge_p10_over_V", "ridge_beading_cv", "ridge_beading_r1", "wide_grain_cv", "wide_edge_um", "wide_fwhm_um", "V_over_W", "ridge_fwhm_um", "ridge_mm", "cut_15", "length_0.4",
         "ends_per_mm", "closed_share", "bead_cv", "bead_r1", "gaps_per_run", "gap_depth", "run_weighted_um", "largest_piece", "floor_level", "floor_grain", "black_share")  # fmt: skip
ORDER = ("all", "vl", "W-D17 pub", "W-I1 pub", "W-D17 fit", "W-I1 fit")


def main() -> None:
    device = sys.argv[1]
    real = [json.loads(line) for line in REAL[device].read_text().splitlines()]
    rows = [json.loads(line) for line in (HERE.parent / "out" / f"net__{device}.jsonl").read_text().splitlines()]
    by = defaultdict(list)
    for r in rows:
        by[r["form"]].append(r)
    forms = [f for f in ORDER if f in by]
    eyes = sorted({r["eye"] for r in rows})
    result = {"device": device, "eyes": eyes, "real_pictures": len(real), "stats": {}}
    text = [f"# Round 3's networks (eyes {', '.join(eyes)}) on {device}: mean over the eyes, and (distance from the real mean in real SDs)", "",
            "| statistic | real mean (SD) | " + " | ".join(forms) + " |", "|---|---|" + "---|" * len(forms)]  # fmt: skip
    for s in STATS:
        values = np.array([r[s] for r in real if r.get(s) is not None], dtype=float)
        if len(values) < 3:
            continue
        mean, sd = float(values.mean()), float(values.std(ddof=1))
        entry = {"real_mean": mean, "real_sd": sd}
        cells = []
        for f in forms:
            got = [r[s] for r in by[f] if r.get(s) is not None]
            if not got:
                cells.append("-")
                continue
            m = float(np.mean(got))
            entry[f] = {"mean": m, "in_sd": (m - mean) / sd if sd > 0 else None, "n": len(got)}
            cells.append(f"{m:.3f} ({(m - mean) / sd:+.1f})")
        result["stats"][s] = entry
        text.append(f"| {s} | {mean:.3f} ({sd:.3f}) | " + " | ".join(cells) + " |")
    # the check's own statistics on the same pictures (no real reference of mine for whole scans of ROSE-1)
    text += ["", "## The check's own statistics on the same network pictures (mean over the eyes)", "", "| statistic | " + " | ".join(forms) + " |", "|---|" + "---|" * len(forms)]
    for s in ("my_ridge_over_W", "my_ridge_over_Vs", "my_ridge_fwhm_um", "my_beading", "my_bead_r1", "my_cut15_over_W", "my_ends_per_mm", "my_closed_share"):
        cells = []
        for f in forms:
            got = [r[s] for r in by[f] if r.get(s) is not None]
            cells.append(f"{np.mean(got):.3f}" if got else "-")
            result["stats"].setdefault(s, {})[f] = float(np.mean(got)) if got else None
        text.append(f"| {s} | " + " | ".join(cells) + " |")
    (HERE.parent / "out" / f"net__{device}.md").write_text("\n".join(text) + "\n")
    (HERE.parent / "out" / f"net__{device}.json").write_text(json.dumps(result, indent=1) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
