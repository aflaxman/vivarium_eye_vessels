"""Scratch: the eight files of count_positive_class.py as one table (least, mean and greatest over
the eyes 6001 to 6008). Usage: summarise_positive_class.py FOLDER OUT_JSON"""

import json
import sys

folder, out = sys.argv[1], sys.argv[2]
eyes = list(range(6001, 6009))
files = {n: json.load(open(f"{folder}/positive_class_eye{n}.json")) for n in eyes}


def span(values: list[float], digits: int = 3) -> dict[str, float]:
    return {
        "least": round(min(values), digits),
        "mean": round(sum(values) / len(values), digits),
        "greatest": round(max(values), digits),
    }


table: dict = {
    "eyes": eyes,
    "script": "protocol/probes/count_positive_class.py",
    "definitions": {},
}
for name in files[6001]["definitions"]:
    rows = [files[n]["definitions"][name] for n in eyes]
    lengths = rows[0]["axis_length_share_in_kept_voxels"].keys()
    table["definitions"][name] = {
        "voxels": span([r["voxels"] for r in rows], 0),
        "held_by_capillary": span([r["held_by_capillary"] for r in rows], 0),
        "held_by_artery_or_vein": span([r["held_by_artery_or_vein"] for r in rows], 0),
        "for_score_K": span(
            [
                r["for_score_K_artery_15um_or_more"] + r["for_score_K_vein_15um_or_more"]
                for r in rows
            ],
            0,
        ),
        "capillary_held_per_mm": span(
            [r["capillary_held_per_mm_of_capillary_axis"] for r in rows], 1
        ),
        "capillary_held_with_share_below_0.05": span(
            [r["capillary_held_with_share_below_0.05"] or 0.0 for r in rows], 4
        ),
        "share_of_lumen_volume": span(
            [r["share_of_lumen_volume_in_kept_voxels"] for r in rows]
        ),
        "axis_length_share": {
            g: span([r["axis_length_share_in_kept_voxels"][g] for r in rows]) for g in lengths
        },
        "under_mask_voxels": span(
            [r["under_another_vessel_of_10um_or_more"]["voxels_in_the_mask"] for r in rows], 0
        ),
        "under_mask_kept": span(
            [
                r["under_another_vessel_of_10um_or_more"]["kept_voxels_in_the_mask"]
                for r in rows
            ],
            0,
        ),
        "under_mask_kept_capillary": span(
            [
                r["under_another_vessel_of_10um_or_more"]["of_them_held_by_capillary"]
                for r in rows
            ],
            0,
        ),
        "pixels_with_a_kept_voxel": span(
            [r["projection"]["with_a_kept_voxel"] for r in rows], 0
        ),
        "pixels_artery_or_vein_15um": span(
            [r["projection"]["with_artery_or_vein_15um_or_more"] for r in rows], 0
        ),
        "pixels_artery_and_vein_15um": span(
            [r["projection"]["with_artery_and_vein_15um_or_more"] for r in rows], 0
        ),
    }
table["per_eye_half_or_axis"] = {
    str(n): {
        "voxels": files[n]["definitions"]["half_or_axis"]["voxels"],
        "held_by_capillary": files[n]["definitions"]["half_or_axis"]["held_by_capillary"],
        "held_by_artery_or_vein": files[n]["definitions"]["half_or_axis"][
            "held_by_artery_or_vein"
        ],
        "half_by_volume_alone": files[n]["definitions"]["half_by_volume (the plan)"][
            "voxels"
        ],
        "deepest_sample_with_a_kept_voxel": max(
            s
            for s, v in enumerate(
                files[n]["definitions"]["half_or_axis"]["kept_voxels_by_depth_sample"]
            )
            if v
        ),
        "lumen_in_grid_mm3": files[n]["volume_check"]["lumen_in_grid_mm3"],
        "capillary_axis_mm": files[n]["length"]["capillaries"]["axis_mm_in_field"],
        "artery_and_vein_axis_mm": files[n]["length"]["arteries_and_veins"][
            "axis_mm_in_field"
        ],
        "share_of_axis_outside_the_16_samples": files[n]["length"]["capillaries"][
            "share_outside_the_16_samples"
        ],
    }
    for n in eyes
}
json.dump(table, open(out, "w"), indent=1)
for name, row in table["definitions"].items():
    a = row["axis_length_share"]
    print(name)
    print(
        "  voxels",
        row["voxels"],
        "cap",
        row["held_by_capillary"],
        "AV",
        row["held_by_artery_or_vein"],
        "K",
        row["for_score_K"],
    )
    print("  cap length", a["capillaries"], "AV length", a["arteries_and_veins"])
    print(
        "  beds",
        {
            b: (a[f"capillaries_bed_{b}"]["least"], a[f"capillaries_bed_{b}"]["greatest"])
            for b in range(5)
        },
    )
    print(
        "  AV by calibre",
        {
            k[19:]: (v["least"], v["greatest"])
            for k, v in a.items()
            if k.startswith("arteries_and_veins_")
        },
    )
    print(
        "  per mm",
        row["capillary_held_per_mm"],
        "below 0.05",
        row["capillary_held_with_share_below_0.05"],
        "volume",
        row["share_of_lumen_volume"],
    )
    print(
        "  U mask",
        row["under_mask_voxels"],
        "kept",
        row["under_mask_kept"],
        "cap",
        row["under_mask_kept_capillary"],
    )
    print(
        "  pixels",
        row["pixels_with_a_kept_voxel"],
        row["pixels_artery_or_vein_15um"],
        row["pixels_artery_and_vein_15um"],
    )
print(json.dumps(table["per_eye_half_or_axis"]))
