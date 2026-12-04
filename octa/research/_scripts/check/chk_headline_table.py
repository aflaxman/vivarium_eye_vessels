"""The headline numbers eye by eye: mine against the author's per-eye records for seeds
2001, 2002, 2011, 2012, and mine for the unseen seeds 2013 and 2014 against the twelve."""
import json
import numpy as np
from chk_compare import pairs

TW = list(range(2001, 2013))
M = {s: json.load(open(f"out/eye_{s}.json")) for s in range(2001, 2015)}


def g(d, path):
    for k in path:
        d = d[k]
    return d


ROWS = [
    ("Arterial terminals, 3 mm", ("fields", "fovea_3mm", "terminals_artery"), 0, "fovea_3mm terminals_artery"),
    ("Venous terminals, 3 mm", ("fields", "fovea_3mm", "terminals_vein"), 0, "fovea_3mm terminals_vein"),
    ("Arterial terminals, 6 mm", ("fields", "fovea_6mm", "terminals_artery"), 0, "fovea_6mm terminals_artery"),
    ("Venous terminals, 6 mm", ("fields", "fovea_6mm", "terminals_vein"), 0, "fovea_6mm terminals_vein"),
    ("Arterial terminals, disc field", ("fields", "disc_4p5mm", "terminals_artery"), 0, "disc_4p5mm terminals_artery"),
    ("Arterial terminals, temporal-superior", ("fields", "temporal_superior_3mm", "terminals_artery"), 0, "temporal_superior_3mm terminals_artery"),
    ("Arterial terminal to nearest venous terminal, 3 mm, median um", ("fields", "fovea_3mm", "artery_terminal_to_other_terminal_um", "median"), 1, "fovea_3mm artery_terminal_to_other_terminal_um median"),
    ("the same, 6 mm", ("fields", "fovea_6mm", "artery_terminal_to_other_terminal_um", "median"), 1, "fovea_6mm artery_terminal_to_other_terminal_um median"),
    ("Venous terminal to nearest arterial terminal, 3 mm, median um", ("fields", "fovea_3mm", "vein_terminal_to_other_terminal_um", "median"), 1, "fovea_3mm vein_terminal_to_other_terminal_um median"),
    ("Arterial terminal to nearest venous vessel, 3 mm, median um", ("fields", "fovea_3mm", "artery_terminal_to_other_vessel_um", "median"), 1, "fovea_3mm artery_terminal_to_other_vessel_um median"),
    ("Tissue to nearest vessel, 3 mm: median um", ("fields", "fovea_3mm", "distance_um", "tissue", "any", "median"), 1, "fovea_3mm tissue to any median"),
    ("90th percentile", ("fields", "fovea_3mm", "distance_um", "tissue", "any", "p90"), 1, "fovea_3mm tissue to any p90"),
    ("99th percentile", ("fields", "fovea_3mm", "distance_um", "tissue", "any", "p99"), 1, "fovea_3mm tissue to any p99"),
    ("largest", ("fields", "fovea_3mm", "distance_um", "tissue", "any", "max"), 1, "fovea_3mm tissue to any max"),
    ("Tissue to nearest vessel, 6 mm: median um", ("fields", "fovea_6mm", "distance_um", "tissue", "any", "median"), 1, "fovea_6mm tissue to any median"),
    ("99th percentile, 6 mm", ("fields", "fovea_6mm", "distance_um", "tissue", "any", "p99"), 1, "fovea_6mm tissue to any p99"),
    ("Tissue to nearest vessel, disc field: median um", ("fields", "disc_4p5mm", "distance_um", "tissue", "any", "median"), 1, "disc_4p5mm tissue to any median"),
    ("Tissue to nearest vessel, temporal-superior: median um", ("fields", "temporal_superior_3mm", "distance_um", "tissue", "any", "median"), 1, "temporal_superior_3mm tissue to any median"),
    ("Tissue to nearest artery, 3 mm: median um", ("fields", "fovea_3mm", "distance_um", "tissue", "artery", "median"), 1, "fovea_3mm tissue to artery median"),
    ("Vessel length, 3 mm, mm/mm2: all", ("fields", "fovea_3mm", "length_mm_per_mm2", "total", "all"), 2, "fovea_3mm length total all"),
    ("thinner than 15 um", ("fields", "fovea_3mm", "length_mm_per_mm2", "as_drawn", "lt15", "all"), 2, "fovea_3mm length lt15"),
    ("15 to 30 um", ("fields", "fovea_3mm", "length_mm_per_mm2", "as_drawn", "15to30", "all"), 2, "fovea_3mm length 15to30"),
    ("30 to 60 um", ("fields", "fovea_3mm", "length_mm_per_mm2", "as_drawn", "30to60", "all"), 2, "fovea_3mm length 30to60"),
    ("Vessel length, 6 mm: all", ("fields", "fovea_6mm", "length_mm_per_mm2", "total", "all"), 2, "fovea_6mm length total all"),
    ("wider than 60 um, 6 mm", ("fields", "fovea_6mm", "length_mm_per_mm2", "as_drawn", "gt60", "all"), 2, "fovea_6mm length gt60"),
    ("Vessel length, disc field: all", ("fields", "disc_4p5mm", "length_mm_per_mm2", "total", "all"), 2, "disc_4p5mm length total all"),
    ("Vessel length, temporal-superior: all", ("fields", "temporal_superior_3mm", "length_mm_per_mm2", "total", "all"), 2, "temporal_superior_3mm length total all"),
    ("Fovea to nearest vessel, um", ("faz", "fovea_to_nearest_um", "any"), 0, "fovea to nearest vessel um"),
    ("Planned zone, radius trait, mm", ("faz", "radius_trait_mm"), 3, None),
    ("Innermost vessel beyond outline, median of 36 sectors, um", ("faz", "sectors_10deg", "innermost_vessel_beyond_outline_um", "median"), 0, "sectors innermost beyond outline median um"),
    ("Area inside innermost vessels, mm2", ("faz", "sectors_10deg", "area_inside_innermost_vessels_mm2"), 2, "sectors area inside innermost mm2"),
    ("Distance on the outline, nasal ray, um", ("faz", "directions", "0", "distance_on_outline_um"), 1, "dir 0 distance on outline um"),
    ("Median distance 0.7 to 1.5 mm out, temporal ray, um", ("faz", "directions", "180", "median_distance_0p7_to_1p5mm_um"), 0, "dir 180 median 0.7-1.5 mm um"),
    ("Artery-vein crossings, eye", ("crossings", "whole_eye_proper"), 0, "eye crossings"),
    ("Arterial channels below q_min", ("state", "channels_below_q_min_artery", "count"), 0, "channels below artery"),
    ("Path arteriole-site-venule, 3 mm, median um", ("state", "fields", "fovea_3mm", "arteriole_site_venule_path_um", "median"), 0, "fovea_3mm path median um"),
    ("All channels drawn: mm/mm2, 3 mm", ("all_channels", "fields", "fovea_3mm", "length_mm_per_mm2"), 2, "fovea_3mm q0 length"),
    ("All channels drawn: median gap, 3 mm, um", ("all_channels", "fields", "fovea_3mm", "tissue_any", "median"), 1, "fovea_3mm q0 tissue median"),
]

theirs = {s: {q: b for q, a, b, k in pairs(s)} for s in (2001, 2002, 2011, 2012)}
lines = ["| Quantity | 2001: check / note's record | 2002 | 2011 | 2012 | 2013 (unseen) | 2014 (unseen) | The twelve eyes of the note: mean (range) | 2013, 2014 inside that range? |", "|---|---|---|---|---|---|---|---|---|"]
inside_count, total = 0, 0
for label, path, nd, key in ROWS:
    cells = [label]
    for s in (2001, 2002, 2011, 2012):
        mine = g(M[s], path)
        if key is None:
            cells.append(f"{mine:.{nd}f}")
        else:
            cells.append(f"{mine:.{nd}f} / {theirs[s][key]:.{nd}f}")
    v12 = np.array([g(M[s], path) for s in TW], float)
    flags = []
    for s in (2013, 2014):
        mine = g(M[s], path)
        cells.append(f"{mine:.{nd}f}")
        ok = v12.min() <= mine <= v12.max()
        z = (mine - v12.mean()) / v12.std(ddof=1) if v12.std() > 0 else 0.0
        flags.append("yes" if ok else f"no ({z:+.1f} sd)")
        total += 1
        inside_count += ok
    cells.append(f"{v12.mean():.{nd}f} ({v12.min():.{nd}f} to {v12.max():.{nd}f})")
    cells.append(", ".join(flags))
    lines.append("| " + " | ".join(cells) + " |")
print("\n".join(lines))
print(f"\n{inside_count} of {total} values of the unseen eyes lie inside the range of the twelve")
open("out/headline_table.md", "w").write("\n".join(lines) + "\n")
