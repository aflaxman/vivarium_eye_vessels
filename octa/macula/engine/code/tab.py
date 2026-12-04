"""The macular numbers of several variants side by side (means over the eyes of work/scan/<name>.json).

    py.sh code/tab.py NAME [NAME ...] [--sd] [--out FILE.md]

No row adds rows up; "real" is what the task and the verified experiments give, a blank where nothing real is
measured by the same code.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROWS = [
    ("eyes", None, "n", ""),
    ("supplying vessels: 20 um and more across the 1.5 mm circle inwards", "supplying_n", ".1f", "14 to 18 described (9 and 7 pairs; no count on a circle)"),
    ("  of them arterial", "supplying_arterial", ".1f", ""),
    ("  their lumen at the entry, median (um)", "supplying_lumen_start_median", ".1f", ""),
    ("  their lumen after 1.2 mm, median (um)", "supplying_lumen_after_1.2mm_median", ".1f", ""),
    ("  share followed for the whole 1.2 mm", "supplying_followed_whole", ".2f", ""),
    ("  side branches per mm of main course (rows of the table)", "side_branches_per_mm", ".2f", "about 10 generations per 1.2 mm = 8.3 per mm (Yu 2010, abstract)"),
    ("  side branches of 15 um and more per mm", "side_branches_15um_per_mm", ".2f", ""),
    ("  lumen of the side branches, median (um)", "side_lumen_median", ".1f", ""),
    ("  Strahler orders dropped along 1.2 mm", "orders_dropped", ".2f", "3.5 (Yu 2010, abstract; reading assumed)"),
    ("  Strahler order at the entry", "order_start", ".2f", ""),
    ("rows across the 0.45 mm circle: all", "rows_on_0.45", ".1f", ""),
    ("  20 um and more", "rows_on_0.45_ge20", ".1f", ""),
    ("  25 um and more", "rows_on_0.45_ge25", ".1f", "look 26 um or wider there: 0.47 per real picture"),
    ("rows across the 0.6 mm circle: all", "rows_on_0.6", ".1f", "stand out in pictures: 4.5 to 5.3"),
    ("  15 um and more", "rows_on_0.6_ge15", ".1f", ""),
    ("  20 um and more", "rows_on_0.6_ge20", ".1f", ""),
    ("rows across the 0.8 mm circle: all", "rows_on_0.8", ".1f", "8.9 to 10.1"),
    ("  15 um and more", "rows_on_0.8_ge15", ".1f", ""),
    ("  20 um and more", "rows_on_0.8_ge20", ".1f", ""),
    ("rows across the 1.0 mm circle: all", "rows_on_1.0", ".1f", "11.9 to 12.6"),
    ("  15 um and more", "rows_on_1.0_ge15", ".1f", ""),
    ("  20 um and more", "rows_on_1.0_ge20", ".1f", ""),
    ("rows across the 1.2 mm circle: all", "rows_on_1.2", ".1f", "13.7 to 15.5"),
    ("  15 um and more", "rows_on_1.2_ge15", ".1f", ""),
    ("  20 um and more", "rows_on_1.2_ge20", ".1f", ""),
    ("  25 um and more", "rows_on_1.2_ge25", ".1f", "9.6 look 26 um or wider"),
    ("  30 um and more", "rows_on_1.2_ge30", ".1f", ""),
    ("straight rows aimed at the fovea on 0.8 mm (200 um straight, within 20 degrees of the radius)", "straight_radial_on_0.8", ".1f", ""),
    ("  the same on 1.2 mm", "straight_radial_on_1.2", ".1f", "spokes of pictures: 4.0"),
    ("  of them 15 um and more, on 1.2 mm", "straight_radial_on_1.2_ge15", ".1f", ""),
    ("share of the rows on 1.2 mm within 20 degrees of the radius", "radial_share_on_1.2", ".2f", ""),
    ("rows of 20 um and more on 0.8, 1.0 and 1.2 mm: share within 20 degrees of the radius", "wide_radial_share", ".2f", "of those that stand out in pictures: 0.38 to 0.40 (rendered 0.45 to 0.49)"),
    ("  share straight over 200 um (length over chord at most 1.03)", "wide_straight_share", ".2f", "of those that stand out in pictures: 0.52 (rendered 0.76 to 0.84)"),
    ("off a straight line over 200 um, median rms (um): rows under 15 um", "rms_um_lt15_median", ".1f", ""),
    ("  rows of 15 to 20 um", "rms_um_15to20_median", ".1f", "lines that look 20 to 26 um wide: 4.4 to 5.7"),
    ("  rows of 20 to 25 um", "rms_um_20to25_median", ".1f", ""),
    ("  rows of 25 um and more", "rms_um_ge25_median", ".1f", ""),
    ("ring 0.5 to 1.4 mm, length by lumen (mm/mm2): under 12 um", "ring_mm_per_mm2_lt12", ".2f", ""),
    ("  12 to 15 um", "ring_mm_per_mm2_12to15", ".2f", ""),
    ("  15 to 20 um", "ring_mm_per_mm2_15to20", ".2f", ""),
    ("  20 to 25 um", "ring_mm_per_mm2_20to25", ".2f", ""),
    ("  25 um and more", "ring_mm_per_mm2_ge25", ".2f", ""),
    ("3 x 3 mm field: all rows (mm/mm2)", "length_mm_per_mm2_3mm_all", ".2f", ""),
    ("  kept at a cut of 15 um of average lumen (mm/mm2)", "kept_mm_per_mm2_cut15", ".2f", "thick vessel marked: 4.4 (ROSE); 2.8 large vessel (OCTA-500)"),
    ("  artery-vein crossings at that cut", "av_crossings_cut15", ".1f", "17.2 +- 8.4 (ROSE-O)"),
    ("  kept at a cut of 20 um (mm/mm2)", "kept_mm_per_mm2_cut20", ".2f", ""),
    ("  artery-vein crossings at that cut", "av_crossings_cut20", ".1f", ""),
    ("within 0.8 mm of the fovea, rows of 20 um and more: length (mm per eye)", "all_mm_within_0.8_ge20", ".2f", ""),
    ("  of it running round the fovea (more than 60 degrees off the radius)", "round_mm_within_0.8_ge20", ".2f", ""),
    ("  rows of 25 um and more: length (mm per eye)", "all_mm_within_0.8_ge25", ".2f", ""),
    ("  of it running round the fovea", "round_mm_within_0.8_ge25", ".2f", ""),
    ("0.8 to 1.5 mm, rows of 20 um and more: length (mm per eye)", "all_mm_0.8_to_1.5_ge20", ".2f", ""),
    ("  of it running round the fovea", "round_mm_0.8_to_1.5_ge20", ".2f", ""),
    ("nearest row to the fovea (mm)", "nearest_node_mm", ".3f", ""),
    ("nearest row of 20 um and more (mm)", "nearest_ge20_mm", ".3f", ""),
    ("nearest row of 30 um and more (mm)", "nearest_ge30_mm", ".3f", ""),
    ("arterial flow into the 1.2 mm circle (mm2 of tissue)", "artery_flow_in_1.2", ".2f", ""),
    ("steps of development (days)", "steps", ".0f", ""),
    ("rows of the node table", "rows", ".0f", ""),
    ("shared edges left", "shared_edges_left", ".2f", ""),
]


def main() -> None:
    names = [a for a in sys.argv[1:] if not a.startswith("--") and not a.endswith(".md")]
    sd = "--sd" in sys.argv
    results = {n: json.loads((HERE / "work" / "scan" / f"{n}.json").read_text()) for n in names}
    lines = ["| quantity | " + " | ".join(names) + " | real |", "|---|" + "---|" * (len(names) + 1)]
    for label, key, fmt, real in ROWS:
        cells = []
        for n in names:
            s = results[n]["summary"]
            if key is None:
                cells.append(str(len(results[n]["eyes"])))
            elif key not in s:
                cells.append("")
            else:
                cell = format(s[key], fmt)
                if sd and key + "_sd" in s:
                    cell += " +- " + format(s[key + "_sd"], fmt)
                cells.append(cell)
        lines.append(f"| {label} | " + " | ".join(cells) + f" | {real} |")
    text = "\n".join(lines) + "\n"
    if "--out" in sys.argv:
        Path(sys.argv[sys.argv.index("--out") + 1]).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
