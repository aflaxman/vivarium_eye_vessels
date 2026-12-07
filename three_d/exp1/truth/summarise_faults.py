"""Print the counts of faults_of_depth.json as one line for each eye, and add the sums
over the eyes to the file under "all_eyes"."""

from __future__ import annotations

import json
import sys

path = sys.argv[1]
found = json.load(open(path))
eyes = found["eyes"]
total: dict[str, float] = {}


def add(name: str, value: float) -> None:
    total[name] = total.get(name, 0) + value


for name, eye in eyes.items():
    through = eye["lumens_through_each_other"]
    grid = eye["the_wider_piece_has_the_voxel"]["model_grid"]
    add("voxels_with_lumen_model_grid", grid["voxels_with_lumen"])
    add("through_each_other:places_in_field", through["places_in_field"])
    add("through_each_other:pairs_of_pieces", through["pairs_through_each_other"])
    add("through_each_other:voxels_of_the_model_grid", through["voxels_of_the_model_grid"])
    add(
        "through_each_other:volume_claimed_twice_um3",
        through["volume_claimed_twice_um3_in_field"],
    )
    for kinds, counts in through["by_kinds"].items():
        add(f"through_each_other:voxels:{kinds}", counts["voxels_of_the_model_grid"])
        add(f"through_each_other:pairs:{kinds}", counts["pairs_of_pieces"])
    for beds, counts in through["by_beds"].get("capillaries", {}).items():
        add(f"through_each_other:capillary_pairs:{beds}", counts["pairs_of_pieces"])
        add(f"through_each_other:capillary_voxels:{beds}", counts["voxels_of_the_model_grid"])
    outside = eye["outside_the_layers_of_the_bed"]
    for group, entry in outside["mm_of_vessel"].items():
        add(f"outside:{group}:length_mm", entry["length_mm"])
        add(f"outside:{group}:centre_outside_mm", entry["centre_outside_mm"])
        add(f"outside:{group}:lumen_reaching_outside_mm", entry["lumen_reaching_outside_mm"])
        add(
            f"outside:{group}:voxels_with_lumen",
            outside["voxels"][group]["voxels_with_lumen"],
        )
        add(f"outside:{group}:voxels_outside", outside["voxels"][group]["voxels_outside"])
    close = eye["nodes_close_together"]
    for key in (
        "pairs_of_nodes_within_10_nm",
        "pairs_of_nodes_within_100_nm",
        "pairs_of_nodes_within_1000_nm",
    ):
        add(f"nodes:{key}", close[key])
    for key in (
        "claimed_by_several_pieces",
        "claimed_by_two_or_more_kinds",
        "claimed_by_two_or_more_beds",
        "claimed_by_two_or_more_kinds_or_beds",
        "at_least_half_lumen",
        "on_a_centre_line",
    ):
        add(f"ties:{key}", grid[key])
    print(
        name,
        "lumen voxels",
        grid["voxels_with_lumen"],
        "| through each other: places",
        through["places_in_field"],
        "pairs",
        through["pairs_through_each_other"],
        "voxels",
        through["voxels_of_the_model_grid"],
        "| nearest nodes nm",
        close["nearest_two_nodes_nm"],
        "within 100 nm",
        close["pairs_of_nodes_within_100_nm"],
        "| two kinds",
        grid["claimed_by_two_or_more_kinds"],
        "two beds",
        grid["claimed_by_two_or_more_beds"],
    )
found["all_eyes"] = {key: round(value, 3) for key, value in sorted(total.items())}
found["all_eyes"]["nearest_two_nodes_nm"] = min(
    e["nodes_close_together"]["nearest_two_nodes_nm"] for e in eyes.values()
)
json.dump(found, open(path, "w"), indent=1)
print(json.dumps(found["all_eyes"], indent=1))
