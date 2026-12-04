"""Collect my ladder rows: round 1's bed, the first rebuild, the mended bed; eyes 6001 to 6008; mean +- SD over eyes."""
import json, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parent.parent / "work"
rows = [
    ("share of the bed's length within 10 degrees of the fibre axis", lambda d: d["share_of_length_within_10_deg_of_the_fibre_axis"], 3),
    ("the same, within 10 degrees of the perpendicular", lambda d: d["share_of_length_within_10_deg_of_the_perpendicular"], 3),
    ("share of the along length with a neighbour to its side within 80 um", lambda d: d["share_of_the_along_length_with_a_neighbour_to_its_side_within_80_um"], 3),
    ("angle between a piece and its neighbour to the side, median (degrees)", lambda d: d["angle_between_neighbours_deg"]["median"], 2),
    ("share of the along length whose neighbour runs within 3 degrees of it", lambda d: d["angle_between_neighbours_deg"]["share_below_3"], 3),
    ("the same within 5 degrees", lambda d: d["angle_between_neighbours_deg"]["share_below_5"], 3),
    ("the same within 10 degrees", lambda d: d["angle_between_neighbours_deg"]["share_below_10"], 3),
    ("distance across to the neighbour, median (um)", lambda d: d["distance_across_to_the_neighbour_um"]["median"], 1),
    ("the same, SD over mean (an even pitch is small)", lambda d: d["distance_across_to_the_neighbour_um"]["sd_over_mean"], 3),
    ("turn of the course over 50 um, median (degrees)", lambda d: d["turn_over_50_um_deg"]["median"], 2),
    ("the same, 90th percentile", lambda d: d["turn_over_50_um_deg"]["p90"], 2),
    ("pieces across the fibres (rungs): share of the bed's length", lambda d: d["rungs"]["share_of_the_bed_length"], 3),
    ("rungs: angle to the capillary beside, median (degrees)", lambda d: d["rungs"]["angle_to_the_capillary_beside_deg_median"], 1),
    ("rungs: share within 10 degrees of square", lambda d: d["rungs"]["share_within_10_deg_of_square"], 3),
]
out = {}
for region in ("field proper", "where the bed is dense"):
    out[region] = []
    print(f"\n### {region}\n| row | round 1's bed | first rebuild | mended |\n|---|---|---|---|")
    for label, fn, dg in rows:
        cells, rec = [], {"row": label}
        for design in ("r1", "first", "mended"):
            v = []
            for e in range(6001, 6009):
                p = W / "ladder" / f"{design}_{e}.json"
                if p.exists():
                    d = json.loads(p.read_text())
                    if region in d:
                        x = fn(d[region])
                        if x is not None and np.isfinite(x):
                            v.append(float(x))
            rec[design] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)), by_eye=[round(x, dg + 1) for x in v]) if len(v) > 1 else None
            cells.append(f"{np.mean(v):.{dg}f} +- {np.std(v, ddof=1):.{dg}f}" if len(v) > 1 else "-")
        out[region].append(rec)
        print("|", label, "|", " | ".join(cells), "|")
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
