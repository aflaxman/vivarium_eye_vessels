"""Beside every set: what its labels mark, next to the real training part's labels and next to the label the same
pictures had before (the sets r2_<pattern>_all_<slab> of round 2).

    /opt/vev/bin/python -I -B set_tables.py        -> out/set_statistics.json, out/set_statistics.md

All three columns are measured by one code, the set maker's label_measures.py: the real training parts in his
work/real_labels.json, the old labels in his work/set_labels.json, the new ones by make_sets.py (out/sets/<set>.json).
Means over the 96 pictures of a set (real: over the pictures of the training part).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402

REAL = json.loads((g.R2SETS / "work" / "real_labels.json").read_text())
OLD = json.loads((g.R2SETS / "work" / "set_labels.json").read_text())
MASK_KEYS = (("fraction", "marked fraction"), ("skeleton_mm_per_mm2", "skeleton, mm/mm2"), ("width_px", "stroke, px (area over skeleton)"), ("share_1_to_2_px", "skeleton 1-2 px wide"),
             ("share_3_to_4_px", "skeleton 3-4 px wide"), ("share_5_px_or_more", "skeleton 5+ px wide"))
ROWS = {
    "svc": [("all", key, text, ("giarratano_all", "all_regions", key)) for key, text in MASK_KEYS]
    + [("thick", key, text, ("rose1_svc_thick", None, key)) for key, text in MASK_KEYS]
    + [("thin", "length_mm_per_mm2", "lines, mm/mm2", ("rose1_svc_thin", None, "length_mm_per_mm2")), ("thin", "off_thick_mm_per_mm2", "lines off thick, mm/mm2", ("rose1_svc_thin", None, "off_thick_mm_per_mm2")),
       ("thin", "share_of_line_pixels_on_thick", "share of line pixels on thick", ("rose1_svc_thin", None, "share_of_line_pixels_on_thick")),
       ("thick_or_thin", "fraction", "thick or thin, marked fraction", ("rose1_svc_thick_or_thin", None, "fraction"))],
    "dvc": [("thin", "length_mm_per_mm2", "lines, mm/mm2", ("rose1_dvc_thin", None, "length_mm_per_mm2")), ("thin", "grown_fraction", "lines grown by a pixel, marked fraction", ("rose1_dvc_thin", None, "grown_fraction"))],
    "inner": [("large", key, text, ("octa500_large", None, key)) for key, text in MASK_KEYS],
}


def real_value(path: tuple) -> float:
    entry = REAL[path[0]]
    if path[1]:
        entry = entry[path[1]]
    return float(entry[path[2]]["mean"])


def old_value(source: str, label: str, key: str) -> float:
    entry = OLD.get(source, {})
    if label == "thick_or_thin":
        return float(entry["thin"]["thick_or_thin_fraction"]["mean"])
    try:
        return float(entry[label][key]["mean"])
    except KeyError:
        return float("nan")


def new_value(pictures: dict, label: str, key: str) -> tuple[float, float]:
    if label == "thick_or_thin":
        values = [p["thick_or_thin_fraction"] for p in pictures.values()]
    else:
        values = [p[label].get(key, np.nan) for p in pictures.values()]
    return float(np.nanmean(values)), float(np.nanstd(values))


def main() -> None:
    out: dict = {}
    lines = ["# Label statistics of the sets g1*", "",
             "Means over the 96 pictures of a set; `real` is the training part of the real set whose policy the label follows (Giarratano regions 1 to 21, ROSE-1 01 to 25, OCTA-500 10301 to 10440); "
             "`before` is the label that the same pictures had in round 2. One code for all three (the set maker's label_measures.py).", "",
             "For `all` the real numbers are of regions of 91 px (17 of 21 lie beside the avascular zone, 4 on it) and the sets' numbers are of whole pictures of 304 px; the rows `regions beside the fovea` compare like with like.", ""]
    for path in sorted((g.OUT / "sets").glob("g1*.json")):
        doc = json.loads(path.read_text())
        name, source = doc["set"], doc["pictures_from"]
        slab = name.rsplit("_", 1)[1]
        pictures = doc["pictures"]
        table = []
        for label, key, text, real_path in ROWS[slab]:
            mean, sd = new_value(pictures, label, key)
            table.append(dict(label=label, quantity=text, real=real_value(real_path), before=old_value(source, label, key), now=mean, now_sd_between_pictures=sd))
        if slab == "svc" and "all_regions_beside" in next(iter(pictures.values())):
            for key, text in MASK_KEYS[:3]:
                values = [p["all_regions_beside"][key] for p in pictures.values()]
                table.append(dict(label="all", quantity=text + ", regions beside the fovea (91 px)", real=float(REAL["giarratano_all"]["regions_beside_the_zone"][key]["mean"]),
                                  before=float(OLD[source]["all_regions_beside_the_fovea"][key]["mean"]), now=float(np.mean(values)), now_sd_between_pictures=float(np.std(values))))
                values = [p["all_region_on_fovea"][key] for p in pictures.values()]
                table.append(dict(label="all", quantity=text + ", region on the fovea (91 px)", real=float(REAL["giarratano_all"]["regions_with_the_zone"][key]["mean"]),
                                  before=float(OLD[source]["all_region_on_the_fovea"][key]["mean"]), now=float(np.mean(values)), now_sd_between_pictures=float(np.std(values))))
        removed = {}
        for p in pictures.values():
            for key, value in p["removed_by_the_truth"].items():
                removed.setdefault(key, []).append(value)
        removed = {k: float(np.mean(v)) for k, v in removed.items()}
        empty = {label: int(sum(1 for p in pictures.values() if p[label].get("fraction", 0.0) == 0.0)) for label in next(iter(pictures.values())) if label in ("all", "thick", "thin", "large")}
        out[name] = dict(pictures_from=source, pictures=len(pictures), parameters=doc["parameters"], table=table, share_of_the_rules_marks_that_the_truth_took_away=removed, pictures_with_an_empty_label=empty)
        lines += [f"## {name}", "", f"Pictures of `{source}` ({len(pictures)}). Share of the rule's marks that the truth took away: " + ", ".join(f"{k} {v:.3f}" for k, v in removed.items()) + ". Pictures with an empty label: "
                  + ", ".join(f"{k} {v}" for k, v in empty.items()) + ".", "", "| label | quantity | real training part | before (round 2 label) | now | SD between pictures |", "|---|---|---|---|---|---|"]
        for r in table:
            lines.append(f"| {r['label']} | {r['quantity']} | {r['real']:.3f} | {r['before']:.3f} | {r['now']:.3f} | {r['now_sd_between_pictures']:.3f} |")
        lines.append("")
    (g.OUT / "set_statistics.json").write_text(json.dumps(out, indent=1))
    (g.OUT / "set_statistics.md").write_text("\n".join(lines) + "\n")
    for name, entry in out.items():
        print(name, "| removed:", {k: round(v, 3) for k, v in entry["share_of_the_rules_marks_that_the_truth_took_away"].items()})
        for r in entry["table"]:
            print(f"    {r['label']:13s} {r['quantity']:58s} real {r['real']:8.3f}  before {r['before']:8.3f}  now {r['now']:8.3f}")


if __name__ == "__main__":
    main()
