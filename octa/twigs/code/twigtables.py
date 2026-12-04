"""Tables of the results of spokes.measure over sets of pictures: one row per quantity and circle."""
from __future__ import annotations

import json

import numpy as np

RADII = ("0.30", "0.45", "0.60", "0.80", "1.00", "1.20")
QUANTITIES = [
    ("stand_out", "vessels that stand out, per circle", "{:.1f}"),
    ("stand_out_wide", "of them 35 um wide or more", "{:.1f}"),
    ("stand_out_width_um_median", "their apparent width (um)", "{:.0f}"),
    ("stand_out_brightness_median", "their brightness (V)", "{:.2f}"),
    ("stand_out_length_over_chord_median", "their length over chord over 200 um", "{:.3f}"),
    ("stand_out_share_straight", "share of them straight (at most 1.03)", "{:.2f}"),
    ("stand_out_angle_deg_median", "their angle to the radius (degrees)", "{:.0f}"),
    ("stand_out_share_within_20deg", "share of them within 20 degrees of the radius", "{:.2f}"),
    ("spokes_standing_out", "spokes among them, per circle", "{:.1f}"),
    ("spokes_all_crossings", "spokes among all crossings, per circle", "{:.1f}"),
    ("crossings", "all crossings, per circle", "{:.0f}"),
    ("all_share_within_20deg", "share of all crossings within 20 degrees (no direction: 0.34)", "{:.2f}"),
    ("all_cos2_mean", "mean cos 2(angle) of all crossings (no direction: +0.33)", "{:+.2f}"),
    ("all_share_straight", "share of all crossings straight over 200 um", "{:.2f}"),
    ("bed_brightness_median", "brightness of the local bed (V)", "{:.2f}"),
    ("bed_brightness_sd_median", "its spread between crossings (V)", "{:.3f}"),
    ("bed_width_um_median", "apparent width of the local bed (um)", "{:.1f}"),
]


def values(block: dict, key: str, radius: str) -> np.ndarray:
    """One value per picture of a set (NaN where the circle was not counted)."""
    out = []
    for item in block.values():
        circle = item["circles"][radius]
        out.append(circle.get(key, np.nan) if circle["counted"] else np.nan)
    return np.array(out, dtype=float)


def cell(block: dict, key: str, radius: str, fmt: str) -> str:
    v = values(block, key, radius)
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return "-"
    return f"{fmt.format(v.mean())} ± {fmt.format(v.std(ddof=1) if len(v) > 1 else 0.0).lstrip('+')}"


def table(sets: dict, radii=RADII, quantities=QUANTITIES) -> str:
    """Markdown: per circle one block of rows, one column per set (mean ± SD between pictures)."""
    names = list(sets)
    lines = ["| circle (mm) | quantity | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for radius in radii:
        n = [int(np.isfinite(values(sets[name], "stand_out", radius)).sum()) for name in names]
        lines.append(f"| {radius} | pictures in which the circle was counted | " + " | ".join(str(k) for k in n) + " |")
        for key, label, fmt in quantities:
            lines.append(f"| {radius} | {label} | " + " | ".join(cell(sets[name], key, radius, fmt) for name in names) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    data = json.load(open(sys.argv[1]))
    print(table(data, quantities=[q for q in QUANTITIES if len(sys.argv) < 3 or q[0] in sys.argv[2:]]))


# ----------------------------------------------------------------------------- rendered pictures and classes of width

WIDTH_CLASSES = ((0.0, 22.0), (22.0, 26.0), (26.0, 30.0), (30.0, 36.0), (36.0, 1e9))
WIDTH_NAMES = ("under 22", "22 to 26", "26 to 30", "30 to 36", "36 and more")


def records(path: str, rule: str, form: str = "loss", eyes: set | None = None) -> dict:
    """The pictures of one rule from a record file of render_rules.py, as a set like those of real pictures."""
    out = {}
    for line in open(path).read().splitlines():
        item = json.loads(line)
        if item["rule"] == rule and item["form"] == form and (eyes is None or item["eye"] in eyes):
            out[f"{item['design']}_{item['eye']}"] = item
    return out


def by_width(block: dict, radius: str) -> list[str]:
    """Vessels that stand out per circle, by class of apparent width: mean over the pictures of a set."""
    cells = []
    for lo, hi in WIDTH_CLASSES:
        counts = []
        for item in block.values():
            circle = item["circles"][radius]
            if not circle["counted"]:
                continue
            n = sum(1 for c in item["crossings"] if c.get("stands_out") and abs(c["radius_mm"] - float(radius)) < 1e-6 and lo <= c["width_um"] < hi)
            counts.append(n / circle["share_of_circle"])
        cells.append(f"{np.mean(counts):.1f}" if counts else "-")
    return cells


def width_table(sets: dict, radii=("0.60", "0.80", "1.00", "1.20")) -> str:
    lines = ["| circle (mm) | set | " + " | ".join(WIDTH_NAMES) + " | all |", "|---|---|" + "---|" * (len(WIDTH_NAMES) + 1)]
    for radius in radii:
        for name, block in sets.items():
            cells = by_width(block, radius)
            total = values(block, "stand_out", radius)
            lines.append(f"| {radius} | {name} | " + " | ".join(cells) + f" | {np.nanmean(total):.1f} |")
    return "\n".join(lines)


def short_table(sets: dict, radii=("0.45", "0.60", "0.80", "1.00", "1.20"), keys=("stand_out", "spokes_all_crossings", "stand_out_length_over_chord_median", "stand_out_share_straight", "stand_out_share_within_20deg", "stand_out_width_um_median", "all_share_within_20deg")) -> str:
    """One row per set and quantity, one column per circle (mean ± SD between pictures)."""
    label = {q[0]: (q[1], q[2]) for q in QUANTITIES}
    lines = ["| quantity | set | " + " | ".join(f"{r} mm" for r in radii) + " |", "|---|---|" + "---|" * len(radii)]
    for key in keys:
        for name, block in sets.items():
            lines.append(f"| {label[key][0]} | {name} | " + " | ".join(cell(block, key, r, label[key][1]) for r in radii) + " |")
    return "\n".join(lines)
