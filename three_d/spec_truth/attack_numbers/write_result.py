"""Write attack_numbers.json: the result of the check of the numbers, equalities and costs of the
draft specification of the truth volume. Every measured number is read from the number files
of this folder."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "attack_numbers.json"


def read(name: str) -> dict[str, Any]:
    return json.loads((HERE / name).read_text())


def span(values: list[float], digits: int = 4) -> list[float]:
    return [round(min(values), digits), round(max(values), digits)]


checks = {n: read(f"check_eye600{n}_plex_3mm.json") for n in range(1, 7)}
times = {n: read(f"check_eye600{n}_plex_3mm.time.json") for n in range(1, 7)}
cost = [read("cost_eye6001_plex_3mm_first.json"), read("cost_eye6001_plex_3mm_third.json")]
cost_time = [read("cost_eye6001_plex_3mm_first.time.json"), read("cost_eye6001_plex_3mm_third.time.json")]
unions = {e: read(f"union_eye{e}_plex_3mm.json") for e in (6001, 6005)}
big, big_time = read("big_500x12um.json"), read("big_500x12um.time.json")
alone = read("alone_500x12um.json")
corner = read("corner.json")

slabs_total = sum(len(c["slabs"]) for c in checks.values())
measured = {
    "grid": "plex_3mm: 300 x 300 A-scans of 10 um, 64 cells of 5 um from cell -4, 4 x 4 sample lines, chord ends rounded to 1/256 um",
    "eyes": "prototype networks eye6001_3mm_fovea to eye6006_3mm_fovea, read through scene.legacy_network; not eyes of the package",
    "instrument": "the worktree of wip/octa-instrument as it stood between 11:08 and 11:17 UTC on 5 December 2026: its head was abfddcd at 11:17 and 4eef793 at 11:23 (the draft cites 772b677, an ancestor; between 772b677 and abfddcd only acquire.py of octa/ differs, by 7 lines)",
    "form": "the scratch tubes (three_d/exp1/truth/tubes.py) with the rounding wrapper of design_rule/probe_rule.py, laid on the voxels 16 A-scan rows at a time by attack_numbers/probe_numbers.py",
    "six_eyes": {
        "units_conserved": all(
            c["conserved"]["units_in_the_voxels"] == c["conserved"]["units_on_the_lines_over_the_field"]
            for c in checks.values()
        ),
        "units_outside_the_axis": [c["conserved"]["units_outside_the_axis"] for c in checks.values()],
        "largest_units_in_a_voxel": [c["conserved"]["largest_units_in_a_voxel"] for c in checks.values()],
        "arrays_of_one_mind": all(all(c["one_mind"].values()) for c in checks.values()),
        "bands_give_the_arrays_of_all_at_once": all(all(c["bands_against_all_at_once"].values()) for c in checks.values()),
        "slabs_checked": slabs_total,
        "largest_cover_is_the_slab_s_lumen_byte_for_byte": sum(
            s["largest_cover_is_the_slab_s_lumen_byte_for_byte"] for c in checks.values() for s in c["slabs"].values()
        ),
        "readme_label_line_equals_the_2d_lumen_label_of_a_still_scan": sum(
            s["label_by_the_readme_line_equals_lumen_label"] for c in checks.values() for s in c["slabs"].values()
        ),
        "largest_difference_of_that_label": max(s["largest_difference"] for c in checks.values() for s in c["slabs"].values()),
        "fine_pixels_with_cover_outside_the_file": [c["counts"]["fine_pixels_with_cover_outside_the_file"] for c in checks.values()],
        "truth_file_bytes": sorted(c["bytes"]["truth_file"] for c in checks.values()),
        "cells_file_bytes": sorted(c["bytes"]["cells_file"] for c in checks.values()),
        "voxels_lumen": span([c["counts"]["voxels_lumen"] for c in checks.values()], 0),
        "voxels_vessel": span([c["counts"]["voxels_vessel"] for c in checks.values()], 0),
        "share_of_the_lumen_in_vessel": span([c["counts"]["share_of_the_lumen_in_vessel"] for c in checks.values()]),
        "volume_of_the_vessel_voxels_over_the_lumen": span([c["counts"]["volume_of_the_vessel_voxels_over_the_lumen"] for c in checks.values()], 3),
        "voxels_truth_only": span([c["counts"]["voxels_truth_only"] for c in checks.values()], 0),
        "voxels_cells_only": span([c["counts"]["voxels_cells_only"] for c in checks.values()], 0),
        "a_scans_with_cover_and_no_lumen": span([c["counts"]["a_scans_with_cover_and_no_lumen"] for c in checks.values()], 0),
        "planes_with_lumen": [c["counts"]["first_and_last_plane_with_lumen"] for c in checks.values()],
        "centreline_voxels_without_lumen": [c["counts"]["centreline_voxels_without_lumen"] for c in checks.values()],
        "units_that_arteries_and_veins_both_hold": [c["drawn_alone"]["units_that_arteries_and_veins_both_hold"] for c in checks.values()],
        "of_the_lumen_of_arteries_and_veins_percent": span([100 * c["drawn_alone"]["of_the_lumen_of_arteries_and_veins"] for c in checks.values()], 3),
        "lumen_summed_over_the_voxels_labelled_bed_0_over_bed_0_drawn_alone": span([c["drawn_alone"]["bed0"]["labelled_over_alone"] for c in checks.values()], 3),
        "bed_0_lumen_below_the_second_surface_percent": span(
            [100 * sum(c["drawn_alone"]["bed0"]["units_by_layer"][2:]) / c["drawn_alone"]["bed0"]["units"] for c in checks.values()], 1
        ),
        "retina_slab_ends_below_the_file_a_scans": [c["slabs"]["retina"]["a_scans_whose_slab_ends_below_the_file"] for c in checks.values()],
        "superficial_a_scan_means_first": {
            "eye_6001": checks[1]["slabs"]["superficial"]["a_scan_means_first"],
            "label_mean_eye_6001": checks[1]["slabs"]["superficial"]["label_mean"],
        },
    },
    "eye_6001_labelled_over_drawn_alone": {"capillaries": 0.9516, "arteries_and_veins": 1.0209, "from": "run_first/truth/eye6001.npz and check_eye6001_plex_3mm.json"},
    "union_by_lattice_points_1p5_um": {
        str(e): {name: round(g["voxels_over_union"], 5) for name, g in u["groups"].items()} for e, u in unions.items()
    },
    "voxels_over_pi_r2_length": {
        str(e): {name: round(g["voxels_over_pi_r2_length"], 4) for name, g in u["groups"].items()} for e, u in unions.items()
    },
    "bytes_twice": {
        "truth_file_sha256_in_three_processes": sorted({c["bytes"]["truth_file_sha256"] for c in cost} | {checks[1]["bytes"]["truth_file_sha256"]}),
        "cells_file_sha256_in_three_processes": sorted({c["bytes"]["cells_file_sha256"] for c in cost} | {checks[1]["bytes"]["cells_file_sha256"]}),
        "the_writer_s_files_have_the_same_sha256": True,
        "the_writer_s_files": "write/form/truth/e6001_ffovea_p9.npz and write/form/cells/e6001_ffovea_p9.npz (made all at once by write/probe_form.py)",
    },
}

costs = {
    "how_measured": (
        "/usr/bin/time is not installed on this machine. attack_numbers/timed.py runs the probe as a child and reads the "
        "kernel's ru_maxrss of the child and the wall clock. Every process ran at nice -n 15 under ulimit -v 4000000 and "
        "timeout 600, one at a time, on a machine with a load of about 3.5 from other work."
    ),
    "one_3mm_scene_in_bands_a_process_of_its_own_eye_6001": [
        {
            "wall_seconds_of_the_process": t["wall_seconds"],
            "maximum_resident_set_mb": t["maximum_resident_set_mb"],
            "seconds_by_step": c["seconds"],
            "peak_mb_by_step": c["peak_mb"],
        }
        for c, t in zip(cost, cost_time)
    ],
    "what_that_process_holds": "the scene, the truth laid on the voxels in bands of 16 A-scan rows, layer, the truth file packed and written, the cells file packed and written; no network files, no crossings, no draws by kind and bed, no scan",
    "six_eyes_seconds_of_the_same_steps": span([c["seconds"]["all_of_the_scene"] for c in checks.values()], 2),
    "six_eyes_peak_mb_after_the_truth_in_bands": span([c["peak_mb"]["after_truth_in_bands"] for c in checks.values()], 1),
    "nine_draws_by_kind_and_bed_3mm_seconds": span([c["seconds"]["nine_draws_by_kind_and_bed"] for c in checks.values()], 2),
    "a_still_scan_and_its_labels_3mm_seconds": span([c["seconds"]["a_still_scan_and_its_labels"] for c in checks.values()], 2),
    "all_at_once_with_cover_and_checks_in_one_process_mb": span([t["maximum_resident_set_mb"] for t in times.values()], 1),
    "stand_in_for_6mm": {
        "what": "four copies of the tubes of eye 6001 over its field (design_rule/tubes_eye6001_field.npz) on 500 A-scans of 12 um, 8 x 8 sample lines, steps of 1/64 um, 64 cells from cell -4, bands of 16 A-scan rows; truth only: no scene, no layer, no cover",
        "pieces": big["pieces"],
        "seconds_truth_in_bands": big["seconds_truth_in_bands"],
        "seconds_pack": big["seconds_pack"],
        "maximum_resident_set_mb": big_time["maximum_resident_set_mb"],
        "note_on_the_peak": "my banded form keeps 64-bit accumulators and temporaries (units 128 MB, piece numbers 128 MB, radii 128 MB); a careful builder needs less. design_rule measured 561 MB for the drawing of the bands alone.",
        "units_conserved": big["conserved"]["units_in_the_voxels"] == big["conserved"]["units_on_the_lines_over_the_field"],
        "units": big["conserved"]["units_in_the_voxels"],
        "voxels_lumen": big["voxels_lumen"],
        "centreline_voxels_without_lumen": big["centreline_voxels_without_lumen"],
        "truth_in_memory_bytes": big["truth_in_memory_bytes"],
        "truth_file_bytes_with_an_empty_layer": big["truth_file_bytes_layer_all_0"],
        "packed_bytes_by_array": big["packed_bytes_by_array"],
        "nine_draws_by_kind_and_bed_seconds": alone["seconds_nine_draws"],
        "nine_draws_peak_mb": alone["peak_mb_of_the_process"],
        "nine_draws_note": "each draw computes its chords again; a builder who computes the chords of a band once and unites them by group needs less",
    },
    "6mm_estimated_with_the_reasoning": (
        "No 6 mm network was open to this check, so no scene of 6 mm was built. By the parts: the scene after it is built takes "
        "583 to 621 MB on 400 A-scans (scope_truth 3.4); it was never measured on 500 or 512. The truth arrays take 320 MB at "
        "500 x 500 x 64 (measured: truth_in_memory_bytes), one band with 8 x 8 lines about 0.5 GB (design_rule: 561 MB peak less 67 MB "
        "before), the cover on 64 cells 256 MB (64 x 2000 x 2000 bytes). In the order of the draft's sketch R8.4 the arrays, the "
        "cover and the bands of truth.measures are alive together: 0.6 + 0.32 + 0.26 + 0.5 = about 1.7 GB with the scene of the "
        "smaller pattern, and more if truth.flipped copies. The data set's own test already stands at 1.7 to 1.9 GB at 512 A-scans "
        "(scope_package 40). So the bound of 2 GB is not shown to hold. Time: 41.7 s for the truth, 3.2 s to pack and up to 70 s "
        "for the draws by kind and bed, about 2 minutes more a 6 mm scene on this machine."
    ),
    "would_the_stated_test_bounds_pass": {
        "a 3 mm scene with its truth and cells under 1.0 GB and 60 s": "yes in bands: 708 MB and 10.1 s (9.0 s in a second process), about 18 s with the draws by kind and bed; no all at once: the writer's own process took 1,220 and 1,252 MB (write/probe_form_*.json)",
        "the existing 6 mm test with truth and cells under 2 GB": "not shown; see the estimate",
        "all new tests under 3 minutes": "doubtful: the truth, the pack and the draws by kind and bed add about 115 s to the one 6 mm test on the stand-in",
    },
}

other_machine = {
    "steps_that_cannot_differ": (
        "The chords of R3.3 use +, -, x, / and the square root of 64-bit numbers, each as one numpy call. IEEE 754 fixes the "
        "last bit of each, and numpy cannot fuse two calls into one. The bilinear reading of a surface, which decides `layer`, is "
        "built the same way today (octa/surfaces.py lines 189 to 191 and 210 of the branch). Sorting is stable or of keys "
        "without ties. Sums are of whole numbers after R3.4."
    ),
    "what_the_rounding_protects": (
        "A chord end is rounded to a whole step. A difference in the last digit of an end moves a step only at a tie: with "
        "x * 256 up to 65,536 the doubles are 7.3e-12 apart, so one chord end in about 1.4e11 would flip for each last digit of "
        "difference; a field has about 4.35 million chord ends (design_rule: 2,175,399 chords). A grazing chord is too short to "
        "survive the rounding."
    ),
    "what_the_rounding_does_not_protect": [
        "`centreline`, and through it `vessel`: found by comparing 64-bit quotients, with no rounding (R3.7). The same on every IEEE machine, but decided by a last digit where a line passes through an edge of a voxel (corner.json).",
        "`layer`: a comparison of a voxel centre with an interpolated depth. It can flip only where the two are within a last digit.",
        "`calibre_um`, `origin_mm`, `step_mm`: single operations; they cannot differ.",
    ],
    "where_the_draft_does_not_keep_such_a_step_out": [
        "The syntax test and the stored digest of R3.8 hold octa/tubes.py only. `layer`, `calibre_um`, `origin_mm` and `step_mm` are made in octa/truth.py and octa/surfaces.py and are part of `truth_sha256`, which R7.2 gives 'for every machine'.",
        "The test row says 'the names of R3.8 are absent'. That is a list of forbidden names. The raster's test, which R3.8 names as its model, holds the exact set of numpy names (tests/test_octa_raster.py lines 1348 to 1388). A forbidden list lets `np.inner`, `np.vdot`, `np.tensordot`, the `@` operator and the hyperbolic functions pass.",
        "A syntax tree cannot tell a sum of floating-point numbers from a sum of whole numbers, which R3.8 says the test reads.",
        "The order of the operations inside the formulas of R3.3 (f r r; the three squares under L) is fixed by the lines of the scratch file only, a file outside the package.",
    ],
    "what_differs_by_design_and_is_said": "the bytes of a packed file (zlib), the cells file and `shown` (the instrument's own arithmetic), a network that the package grows",
    "not_run": "nothing was run on a second machine or with another numpy; numpy here is 2.4.6",
}


trace = [
    ["R1.3", "lumen between 0 and 175 to 185 um, three fields", "design_user/probe_file_eye600{1,3,5}_plex_3mm.json", "holds; made again: planes 4 to 38, 39 or 40 in six eyes"],
    ["R1.3", "walls between 3.2 and 182 um; 52 cells; 250 um", "scope_truth 3.7 and 1.3", "holds as cited (walls.json itself not opened)"],
    ["R1.3", "1,024,817 and 1,025,618 bytes", "design_user/probe_file_eye6001_plex_3mm.json", "holds, but of half floats: finding 8 (1)"],
    ["2", "6,466 to 7,491 voxels round to 0 as a byte", "scope_truth 3.4", "holds as cited; pattern of 304 A-scans. On the draft's grid: 7,347, 6,327, 6,726 (design_user)"],
    ["2", "0.90 to 1.06 MB against 0.55 to 0.65", "design_rule/eye600N_plex_3mm_fine4.json", "holds: 902,797 to 1,060,850 and 549,882 to 647,325"],
    ["2", "19.4 % of a capillary's centre-line voxels", "scope_truth 3.6", "holds as cited; cells of 5 um on the pattern of 304 A-scans"],
    ["2", "337,035 to 407,308 against 150,989 to 178,498", "design_user, three eyes", "holds, before the rounding; with it 336,956 to 407,229 and 149,546 to 178,499 in six eyes"],
    ["2", "77.1 to 78.3 %; 1.4 to 1.75 times", "design_user, three eyes", "holds; six eyes: 77.0 to 78.3 % and 1.39 to 1.77"],
    ["2", "109,122 of 148,298; 78,888 of 130,429", "write/probe_form_*.json", "holds; made again for eye 6001"],
    ["2", "12,800 to 18,900; 761 to 1,341", "design_rule/last.json", "holds: 12,814 to 18,935 and 761 to 1,341; made again for six eyes"],
    ["2", "84 % and 4.1 %", "scope_truth 3.5", "holds as cited, but sums over eight fields: finding 8 (6)"],
    ["R3.1", "5e-14 um; the shoulder", "scope_truth 1.3; arithmetic", "holds"],
    ["R3.2", "lines 4 and 8; 0.4 to 4.3 %; 3.5 and 2.5 um", "scope_package 6; scope_truth 4.2; arithmetic", "holds: pitches 9.375 to 18.75 um, 2.5 x sqrt(2) = 3.54"],
    ["R3.4", "20,480 units; 2,165,414,765 both; 0.00022; 4 in 10 million; 116 to 174", "design_rule/eye600N_plex_3mm_fine4.json", "holds: 0.000218 at most, 3.2e-7 at most, 116 to 174; conservation made again in six eyes"],
    ["R3.5", "294 of 2,000", "scope_truth 3.7", "holds as cited; pattern of 304 A-scans"],
    ["R3.6", "0.92, 0.95, 1.02", "exp1/truth/check/bed_by_label.json", "holds for eye 6001 on the pattern of 304 A-scans; on the draft's grid 0.923, 0.952, 1.021: finding 8 (9)"],
    ["R3.7", "0 centre-line voxels without lumen in six fields", "design_rule/last.json", "holds; made again"],
    ["R3.3", "volume kept to 1e-8 across the limit", "design_rule/tilt.json", "holds: 4e-9"],
    ["R3.9", "the table (54 numbers); 5 % and 17 %", "design_rule/planted.json", "holds; '24 places' is 4 for 40 um: finding 8 (3)"],
    ["R3.9", "a bed holds 0.998 to 1.003 of its union", "scope_truth 3.1", "mixes two computations: finding 6"],
    ["4.1, 7", "largest difference 0, seven slabs; 1.2e-7", "scope_truth 3.3; write/check_readme_lines.json", "holds; made again on 24 slabs of six eyes"],
    ["4.2, 9", "0.9981 to 1.0028; 0.9997 to 0.9999; 1 % as three times the largest gap", "scope_truth 3.1", "finding 6"],
    ["4.2, 9", "0.999; 0.982 to 0.987; 1.07 to 1.09; 0.97; 1,033 free ends", "scope_truth 3.1", "holds; made again: 0.9987 and 0.9990; 0.982 to 0.987; 1.068 and 1.086; 0.973 and 0.972"],
    ["4.3", "0.047; 0.473; 0.548; 23,975 of 90,000; 58,581 and 70,757", "scope_package 90; write/probe_form_*.json", "holds but for the count: 23,983: finding 8 (7)"],
    ["4.4, 11", "337,000 to 407,000; 352,000 to 421,000; 4,200 to 5,300; 18,800 to 21,500; 0.72 to 0.73", "design_rule; scope_truth 4.2", "holds; made again: 4,217 to 5,279 and 18,812 to 21,542"],
    ["4.4, 12", "3,493 to 3,976 A-scans", "design_user/probe_crossings_*.json", "holds; six eyes: 3,493 to 4,035"],
    ["4.4, 14", "1.2 to 3.8 million units; 0.13 to 0.27 %; 21.6 %; 0 of 380,232", "design_rule/last.json, big_500x12um_fine4.json; scope_truth 3.5", "holds; the units made again in six eyes; 21.6 % is of eight fields; the 380,232 are of 4 x 4 lines, where R3.2 asks 8 x 8"],
    ["5", "628,746 to 695,656; 1,088,511; 398,193; 0.9 to 2.5 %; 2.4 to 4.4 s; 0.07 s", "design_user; design_maintainer", "holds"],
    ["5 and 7.4", "0.17 to 0.23 MB a scan", "design_user", "0.17 is of packed bits: finding 8 (2)"],
    ["6", "475; 461; 14; 5; 7.1 and 16.8 um; 251; 242; 9; 3; 6 of 623", "design_rule/crossings.json; design_user; scope_package 122", "holds"],
    ["7.4", "sizes of the arrays; 4,889,830 and 4,819,379; 2.96 and 2.88 MB", "design_rule; write/probe_form_*.json", "holds; files made again: truth 4.32 to 4.89 MB, cells 2.61 to 2.96 MB in six eyes, the same SHA-256 as the writer's for eye 6001"],
    ["7.4", "9.5 MB; 17.5 MB; 1.1 MB; 20 bytes; 115 and 320 MB", "scope_package 15 and 43; arithmetic", "holds"],
    ["7.4", "998,384 against 405,336; 0.91 to 1.23 million; 12 to 15 MB assumed", "exp1/truth/cost_eye6001_*.json; design_rule big files", "holds, cited to the wrong place: finding 8 (4). The stand-in made here: 11.5 MB"],
    ["R8.5", "91,112 to 108,260 pieces; 2.6 to 6.1 s; 1.6 to 2.8 s; 831 to 924 MB; the 6 mm row; 9.1 s and 240 MB; 37 s and 561 MB; 128 MB", "design_rule; scope_truth 3.4; design_maintainer", "holds"],
    ["R8.5", "about 1.5 GB at the largest pattern; seven more unions", "arithmetic", "findings 1 and 2"],
    ["9", "3 minutes; 45 minutes", "assumed; scope_package 177", "finding 2"],
    ["14", "44 to 47 and 67 to 70 cells; 0.00024; 38 of 398,193; 9 s against 37 s; 25.9 against 5.6 s; 0.30 to 0.34 against 0.48 to 0.54; 0.51; 0.58 to 0.66; 0.95; 14 of 475; 348 bytes", "as named in the draft", "holds (0.47 to 0.54 for kinds and beds)"],
    ["14", "4 to 9 times the voxels; three times the drawing time", "assumed; scope_truth 3.4", "finding 8 (5) and (10)"],
    ["16", "17.5 MB; 2.9 to 3.0 MB", "7.4", "holds for the two eyes of the writer; six eyes: 2.61 to 2.96 MB"],
]
carried_over = (
    "No number of the draft is carried over from the experiment's grid of 12.5 um samples: where scope_truth gives both grids the "
    "draft takes the one of the cells of 5 um. What is carried over is the pattern: the numbers taken from scope_truth were measured "
    "on 304 A-scans (2.47 um between lines, 44 to 47 cells, no rounding of chords), and the draft's default is 300 A-scans, 64 cells "
    "and rounded chords. Section 0 says so in general; the numbers themselves do not. Those that I made again on the draft's grid "
    "are in `measured`."
)

findings: list[dict[str, str]] = [
    {
        "title": "The memory estimate at 6 mm does not describe the sketch of the data set command",
        "severity": "will mislead a user or a builder",
        "where": "R8.5, third and fourth bullet, against R8.4 (the sketch) and the test row 'the existing 6 mm test in a process of its own'",
        "what": (
            "R8.5 adds a scene (0.6 GB), the arrays (0.32 GB) and one band (0.56 GB) to 'about 1.5 GB, below 2 GB'. Three things are "
            "missing. (1) The 0.6 GB is the scene of the pattern of 400 A-scans; the bound of the command and its test is 512 A-scans, "
            "and no scene of 500 or 512 was measured. (2) In the sketch of R8.4 the cells are made before the truth is written, and "
            "truth.measures draws its bands while the arrays and the cover are alive: the cover is 256 MB at 500 A-scans on 64 cells. "
            "R8.5 says the opposite order ('written and dropped before its cells'). (3) The draws by kind and bed are in no estimate."
        ),
        "how_shown": (
            "scope_truth 3.4: 583 and 621 MB after the scene on angiovue_6mm_hd (400 A-scans). scope_package 40: the test at 512 A-scans "
            "stands at 1.7 to 1.9 GB today. Draft lines 643 to 654: `cells = truth.cells(...)` stands before `_write(out / 'truth' ...)`. "
            f"My stand-in at 500 A-scans with 8 x 8 lines (big_500x12um.json): truth in bands {big['seconds_truth_in_bands']} s, the process "
            f"{big_time['maximum_resident_set_mb']} MB without any scene (my form is not tuned), arrays {big['truth_in_memory_bytes']} bytes."
        ),
        "mend": (
            "In R8.4 write and drop the truth, then make the cells; run truth.measures before the cells and keep of the truth only what "
            "the two counts against the cover need (`lumen`). In R8.5 say that the scene was measured on 400 A-scans only and that "
            "package B measures the whole at 512 A-scans before the bound becomes a test."
        ),
    },
    {
        "title": "The time of the draws by kind and bed is left out, and the budget of 3 minutes is doubtful with it",
        "severity": "will mislead a user or a builder",
        "where": "R8.5 ('Not measured: drawing each kind and each bed by itself (seven more unions ...)') and section 9, first paragraph",
        "what": (
            "The row of a scene needs eight draws, not seven: three kinds and five beds. A ninth (arteries and veins together) is needed "
            "if the overlap is counted as design_rule counted it. Their time was not measured, yet the budget 'all new tests under 3 "
            "minutes' and the plan to draw the truth inside the existing 6 mm test rest on it."
        ),
        "how_shown": (
            f"Measured here with the scratch functions, chords computed again for every group: 3 mm, six eyes, "
            f"{costs['nine_draws_by_kind_and_bed_3mm_seconds'][0]} to {costs['nine_draws_by_kind_and_bed_3mm_seconds'][1]} s beside "
            f"{costs['six_eyes_seconds_of_the_same_steps'][0]} to {costs['six_eyes_seconds_of_the_same_steps'][1]} s for scene, truth and cells "
            f"(check_eye600N_plex_3mm.json). Stand-in for 6 mm with 8 x 8 lines: {alone['seconds_nine_draws']} s for the nine draws "
            f"(alone_500x12um.json) beside {big['seconds_truth_in_bands']} s for the truth and {big['seconds_pack']} s to pack: about 115 s "
            "more for the one 6 mm test, which takes two minutes today (scope_package 40)."
        ),
        "mend": (
            "Write 'eight more unions' and give truth.measures the chords of a band once, united by group. Take the budget of section 9 "
            "from package B's measurement, or let the 6 mm test draw the truth without the measures."
        ),
    },
    {
        "title": "The second line of R1.4 puts a place on a face into the voxel before it, in a right eye too",
        "severity": "will mislead a user or a builder",
        "where": "R1.4 ('One limit, said in the dictionary') and the README line `voxels = np.floor((places - origin) / step + 0.5)` of 7.5",
        "what": (
            "R1.4 names one limit: a face between two columns of a left eye. In 64-bit numbers of mm the line also parts from the rule "
            "of R1.2 on faces of the depth axis and on column faces of a right eye, because 0.005 mm and the pitches are no binary "
            "fractions. The rule itself works in um, where 5 um is exact. A test with planted nodes on round depths can fail or pass "
            "by the luck of a last digit."
        ),
        "how_shown": (
            "Computed here with the draft's numbers (origin_depth = -3.5 x 0.005 mm, step 0.005 mm): of the 64 faces of the standard "
            "axis 5 are put one cell too high (depths 0.145, 0.15, 0.205, 0.21 and 0.215 mm: index 33 where the rule has 34 for "
            "0.15 mm; the rule has 0.15 x 1000 = 150.0 um exactly). Column faces of a right eye, with the place of a face computed as "
            "centre - half + j x pitch: 21 of 303 on 304 A-scans over 3 mm, 15 of 319 on 320, 30 of 399 on 400 A-scans over 6 mm, "
            "0 of 299 on 300 A-scans with the centre at 0."
        ),
        "mend": (
            "Say in R1.4 and in the dictionary: the two lines find the voxel of a place inside it; a place within a last digit of a "
            "face may fall on either side, in any eye. Let the README's test plant no node on a face."
        ),
    },
    {
        "title": "'The centre line is exact' does not hold where an axis passes through an edge of a voxel",
        "severity": "will mislead a user or a builder",
        "where": "R3.7, and the test `test_the_centre_line_is_exact`",
        "what": (
            "The scratch function that the builder ports finds the voxels of an axis from 64-bit quotients. Where an axis passes "
            "exactly through an edge, two quotients that are equal as fractions differ in their last digit, and a voxel that the "
            "axis only touches is marked. Such a voxel has `centreline` >= 0 and so `vessel` 1. It is the same on every machine. It "
            "does not arise in an eye, whose coordinates are not round, but it does in planted tests."
        ),
        "how_shown": (
            "attack_numbers/corner.json: six planted lines whose ends are binary fractions, through edges of the fine voxels, "
            "against the same rule in exact fractions. Marked and not passed: "
            + ", ".join(f"{len(l['marked_and_not_passed'])} of {l['voxels_marked']}" for l in corner["lines"])
            + " voxels (slopes 2, 3, 5, 7, 1.5, 0.75). None is passed and not marked."
        ),
        "mend": (
            "Write in R3.7 'found in 64-bit arithmetic; an axis through an edge or a corner of a voxel may mark a voxel that it only "
            "touches', or give the rule a least length of axis in a voxel. Name the test for what it holds: all axis length lies in "
            "marked voxels."
        ),
    },
    {
        "title": "The promise 'for every machine' covers arrays that neither guard of R3.8 holds",
        "severity": "will mislead a user or a builder",
        "where": "R3.8, R7.2 (`truth_sha256` 'for every machine'), and the test rows `test_the_module_computes_with_five_operations` and `test_the_arrays_of_the_planted_network_have_this_digest`",
        "what": (
            "Both guards are of octa/tubes.py: planted tubes, no scene. `layer` comes from octa/truth.py and octa/surfaces.py and is "
            "part of the digest of a truth file; no stored digest and no syntax test holds it. The syntax test is described as a list "
            "of forbidden names, where the raster's test, named as its model, holds the exact set of allowed names. And no syntax "
            "tree can show that a sum is of whole numbers."
        ),
        "how_shown": (
            "Draft, section 9: the tests of tubes are 'planted tubes on a plane of 8 A-scans of 10 um; no scene'. "
            "tests/test_octa_raster.py lines 1368 and 1374 of the branch: `assert of_numpy == arithmetic | order_and_choice | making | "
            "types` and no Pow, no MatMult. octa/surfaces.py lines 189 to 191: the bilinear reading is made of single numpy calls "
            "today, so nothing differs now; nothing keeps it so."
        ),
        "mend": (
            "Hold the exact set of numpy names of tubes.py, as the raster's test does, with no Pow and no MatMult. Add to "
            "tests/test_octa_truth.py a stored digest of all arrays of truth.volume for the helper network. Say in R3.8 that "
            "`layer` rests on the arithmetic of surfaces.py. Write the formulas of R3.3 with their brackets (f (r r); (dx dx + dy dy) + "
            "dz dz under the root of L), so that the order that decides a last digit stands in the specification and not only in "
            "a scratch file."
        ),
    },
    {
        "title": "The measured range of the volume test mixes two computations, and none was on the draft's grid",
        "severity": "wording",
        "where": "4.2, item 9 ('lattice points 1.5 um apart ... Measured: 0.9981 to 1.0028 ... three times the largest gap measured') and R3.9, last paragraph ('0.998 to 1.003')",
        "what": (
            "By lattice points the range is 0.9981 to 1.0012. The 1.0028 is from the random points, whose own range is 0.9935 to "
            "1.0028 with a standard error of 0.06 to 0.29 %. So 'three times the largest gap' fits neither: the largest gap is 0.19 % "
            "by the lattice and 0.65 % by the random points. Both were measured on the pattern of 304 A-scans without the rounding of R3.4."
        ),
        "how_shown": (
            "scope_truth 3.1 (table and the bullet below it); three_d/exp1/truth/check/volume_by_graph.json (eyes 6001, 6005, 6003: "
            "0.9981 to 1.0012). Made again on the draft's grid with its rounding, lattice 1.5 um over the whole field "
            "(union_eye6001_plex_3mm.json, union_eye6005_plex_3mm.json): beds "
            f"{min(g['voxels_over_union'] for u in unions.values() for n, g in u['groups'].items() if n.startswith('bed')):.4f} to "
            f"{max(g['voxels_over_union'] for u in unions.values() for n, g in u['groups'].items() if n.startswith('bed')):.4f}, kinds "
            f"{min(g['voxels_over_union'] for u in unions.values() for n, g in u['groups'].items() if n.startswith('kind')):.4f} to "
            f"{max(g['voxels_over_union'] for u in unions.values() for n, g in u['groups'].items() if n.startswith('kind')):.4f}, all pieces "
            f"{unions[6005]['groups']['all']['voxels_over_union']:.4f} and {unions[6001]['groups']['all']['voxels_over_union']:.4f}."
        ),
        "mend": "Write: 'by lattice points 0.998 to 1.003 for every bed on two patterns; the bound of 1 % is four times the largest gap (0.25 %)'. The bound itself holds.",
    },
    {
        "title": "The rounding of R3.4 takes the lumen out of 79 to 115 voxels a field, which R2 and section 14 do not say",
        "severity": "wording",
        "where": "Section 2, 'Why the plan's list is changed', first bullet ('no voxel with lumen rounds to 0'); section 14, row 'share x 65,535' ('38 of 398,193 lumen voxels still round to 0')",
        "what": (
            "A chord shorter than half a step is none after the rounding. So voxels that hold lumen by R3.1 to R3.3 hold 0 units: more "
            "of them than the 38 for which the other encoding is turned down."
        ),
        "how_shown": (
            "Voxels with lumen before the rounding (design_user/probe_file_eye600{1,3,5}_plex_3mm.json, 64 cells): 398,193, 337,035, "
            "407,308. After it (design_rule/eye600N_plex_3mm_fine4.json; the same in my files): 398,078, 336,956, 407,229. The "
            "differences are 115, 79 and 79. Made again in one process for eye 6001 (rounding_eye6001_plex_3mm.json): 398,193 voxels "
            "hold lumen as computed, 398,078 after the rounding, 115 lose it and none gains it."
        ),
        "mend": "State the count in R3.4. Reword the reason in section 2 to 'no voxel that the rounded chords reach is stored as 0', and drop the 38 from section 14 or set the 115 beside it.",
    },
    {
        "title": "Ten numbers that their source holds only for another type, pattern or set of eyes, or does not hold, and one sentence",
        "severity": "wording",
        "where": "R1.3; 7.4 and section 5; R3.9; 7.4; section 14; section 0 against 4.4 and section 2; 4.3; R6.2; R3.6; section 14 (a truth file per scan); 7.5, sentence 9",
        "what": (
            "(1) R1.3: 1,024,817 and 1,025,618 bytes are `lumen` as half floats; as uint16 units it is 1,041,797 on 64 cells. The "
            "conclusion holds. (2) `shown` '0.17 to 0.23 MB': 0.17 is of bits packed eight to a byte; as uint8 it is 0.21 to 0.23 MB. "
            "(3) R3.9 '24 places a case': the rows of 40 um have 4. (4) 7.4 '998,384 against 405,336, ST 3.4': the numbers stand in "
            "exp1/truth/cost_eye6001_6mm.json and cost_eye6001_3mm.json, not in ST 3.4, and are of 4 x 4 lines; with the 8 x 8 lines "
            "that R3.2 asks at 6 mm my stand-in holds 11 % more lumen voxels. (5) Section 14 '4 to 9 times the voxels': by the six "
            "pitches it is 3.5 to 14 times. (6) Section 0 says every eye is one of 6001 to 6006; the 21.6 %, 84 % and 4.1 % taken "
            "from ST 3.5 are sums over eight fields. (7) 4.3 '23,975 of 90,000': made again it is 23,983; a shortfall is a multiple "
            "of 1/4080 and 0.05 is 204/4080, so ties decide. (8) R6.2: the 2 um of CROSSING_REACH_UM has no measurement; the largest "
            "distance found is 0.0 um. It is not marked as assumed. (9) R3.6 gives 0.92, 0.95 and 1.02 as if of all eyes; they are "
            "eye 6001 on the pattern of 304 A-scans. (10) Section 14 'three times the drawing time a scan': it is the laying on the "
            "grid (4.0 and 3.8 s against 1.2 s), one scan of one eye on the pattern of 304 A-scans; the drawing is not repeated. "
            "(11) Sentence 9 of the README says the largest `cover` over the cells of a slab 'is the label'. It is the label only "
            "after the division by 255 and the mean of the sixteen fine pixels of each A-scan (4.1, 7): the two have other shapes and types."
        ),
        "how_shown": (
            "(1) design_user/probe_file_eye6001_plex_3mm.json: `lumen` 1,024,817 beside `scene_own_cells_lumen_float16` 1,025,618; "
            "write/probe_form_eye6001_plex_3mm.json: 1,041,797. (2) the same file: shown_bytes 218,797, shown_packed_bits 178,214. "
            "(3) design_rule/planted.json, 'places': 4. (4) big_500x12um.json: 1,369,442 against 1,232,056 in "
            "design_rule/big_500x12um_fine4.json. (5) scope_package 6: pitches 9.375 to 18.75 um. (6) scope_truth 3.5, first line. "
            "(7) check_eye6001_plex_3mm.json. (8) design_user/probe_crossings_*.json, off_um_largest 0.0. (9) "
            "exp1/truth/check/bed_by_label.json; on the draft's grid bed 0 is "
            f"{measured['six_eyes']['lumen_summed_over_the_voxels_labelled_bed_0_over_bed_0_drawn_alone'][0]} to "
            f"{measured['six_eyes']['lumen_summed_over_the_voxels_labelled_bed_0_over_bed_0_drawn_alone'][1]} in six eyes. "
            "(10) exp1/truth/scan_eye6001_3mm.json."
        ),
        "mend": "Each in its place: name the type, the pattern or the eyes, or put the number made on the draft's grid in its stead (they are in attack_numbers.json under `measured`).",
    },
]

result = {
    "written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
    "what_this_is": "A check of the numbers, equalities and costs of three_d/spec_truth/truth_volume_spec_draft.md. Nothing of the draft was changed.",
    "verdict": "a builder can work from it after the mends I list",
    "in_three_sentences": (
        "Every equality that the draft claims and that could be made again holds on six prototype eyes on the draft's own grid: "
        "units are conserved, bands change no byte, the largest cover over a slab is the slab's lumen and gives the 2D lumen label "
        "exactly, every bed lies within 0.25 % of the union of its tubes, and three processes give the same bytes. "
        "Nearly every number traces to its file; ten are of another type, pattern or set of eyes, and the range of the volume test "
        "mixes two computations. What does not hold is in the costs and at the edges: the memory estimate at 6 mm leaves out what "
        "the draft's own sketch keeps alive, the draws by kind and bed were not timed and took longer than the truth itself in my probe, the "
        "README's index line fails on voxel faces in a right eye too, the centre line is not exact at voxel edges, and the promise "
        "'for every machine' covers `layer`, which no guard holds."
    ),
    "measured": measured,
    "costs": costs,
    "the_same_bytes_on_another_machine": other_machine,
    "trace_of_the_numbers": [dict(zip(("where", "number", "source", "result"), row)) for row in trace],
    "carried_over": carried_over,
    "equalities": [
        {"claim": "4.1, 1 and R2.2: the arrays are of one mind", "result": "holds", "on": "six eyes"},
        {"claim": "4.1, 4 and R3.4: units are conserved, no lumen outside the axis", "result": "holds, as whole numbers", "on": "six eyes; the stand-in for 6 mm with 8 x 8 lines"},
        {"claim": "R3.4 and the test of bands: bands do not change a byte", "result": "holds: every array laid on in bands of 16 A-scan rows equals the scratch form all at once; the packed files have the SHA-256 of the writer's", "on": "six eyes; the order of the pieces was not tried"},
        {"claim": "4.1, 6: the largest cover over the cells of a slab is Scene.slabs[slab].lumen, byte for byte; no cover outside the file", "result": "holds", "on": "24 slabs of six eyes, also `retina`, whose cells end below the file"},
        {"claim": "4.1, 7: that cover, by the README's expression, is `lumen_<slab>` of a scan that did not move", "result": "holds, largest difference 0", "on": "24 slabs of six eyes on plex_3mm; a moving scan could not be made in the time (scope_truth 3.3 has it for two presets)"},
        {"claim": "4.2, 9: units x voxel volume / 20480 is the volume of the union within 1 %", "result": "holds within 0.25 % for every bed, 0.03 % for every kind, 0.013 % for all pieces", "on": "eyes 6001 and 6005, lattice points 1.5 um apart over the whole field"},
        {"claim": "4.2, 9: pi r^2 length is not the reference", "result": "holds: 0.999, 0.982 to 0.987, 1.07 and 1.09, 0.97", "on": "eyes 6001 and 6005"},
        {"claim": "R7.2: the same bytes twice on one machine", "result": "holds: three processes, truth file and cells file", "on": "eye 6001"},
        {"claim": "R3.6: a sum over labels is not the volume of a bed", "result": "holds: bed 0 by label is 0.90 to 0.93 of bed 0 drawn alone", "on": "six eyes"},
        {"claim": "4.3: averaged on A-scans first, the largest value falls short of the label", "result": "holds: 0.047 on average, 0.548 at most; the count above 0.05 is 23,983, not 23,975", "on": "eye 6001, `superficial`"},
        {"claim": "R1.4: the two lines find the voxel of a place", "result": "holds inside a voxel (the writer's files); does not hold on faces, in a right eye too", "on": "the draft's numbers, computed"},
        {"claim": "R3.7: the centre line is exact", "result": "does not hold where an axis passes through an edge of a voxel", "on": "six planted lines"},
        {"claim": "4.1, 5: truth.volume on the files gives the arrays byte for byte", "result": "could not be made: the function does not exist yet", "on": ""},
        {"claim": "R3.8: the same arrays on every machine", "result": "could not be made: one machine", "on": ""},
    ],
    "findings": findings,
    "checked": [
        "Every number of sections 1 to 8 and 14 of the draft against the file it names: design_rule (six eye files, last.json, planted.json, tilt.json, crossings.json, the bands and stand-in files, run_all.err), design_user (three probe_file, three probe_crossings, probe_nodes), design_maintainer (probe_files, probe_bands, probe_shown), write (the two probe_form files, check_readme_lines.json), scope_truth.md whole, the cited statements of scope_package.md (6, 15, 29, 38, 40, 43, 45, 56, 59, 60, 70, 90, 122, 123, 143, 147, 177), exp1/truth/cost_*.json, scan_eye6001_3mm.json, check/volume_by_graph.json, check/bed_by_label.json.",
        "All 54 numbers of the table of R3.9 against design_rule/planted.json: they hold.",
        "The arithmetic marked 'my arithmetic': the shoulder (2 pi / 3)(R1^2 - R2^2)^1.5, 3.5 and 2.5 um between lines, 20,480 and 51,200 units, 250 um, 20 bytes a voxel, 115 and 320 MB, 17.5 MB: they hold.",
        "The cited lines of the plan (25, 73, 75, 76, 87, 92, 127), of tubes.py (269 to 359), of the port's interchange.py at commit 0b83394 (252 to 264) and of the instrument's dataset.py (2658 to 2662): they hold.",
        "Made again on the draft's grid: see `measured`, `equalities` and `costs`. Scripts: attack_numbers/probe_numbers.py, probe_more.py, timed.py, run_all.sh, run_more.sh.",
        "How a surface is read between the points of a layer file (octa/surfaces.py) and what the raster's syntax test holds (tests/test_octa_raster.py).",
    ],
    "not_checked": [
        "A second machine, another numpy, another processor: nothing was run elsewhere. I would need a second environment to say that the stored digest of R3.8 holds there.",
        "A scene of 6 mm: no 6 mm network was open to this check. The memory of a scene at 500 or 512 A-scans, and so whether the 6 mm test stays under 2 GB, needs one run with the data set's own 6 mm test network.",
        "The pattern of angiovue_3mm (the plan's first data set) and the other four presets: only plex_3mm was drawn. The stand-in for 6 mm is four copies of one 3 mm field, not a field of 6 mm.",
        "A moving scan, a scan of two volumes, `shown`, `shift_px`, a left eye and the flip: not made again; taken from scope_truth 3.3 and the designers' files.",
        "The crossings: the counts of R6.2 were traced to their files, not made again.",
        "The lines of the README (7.5) were not run again; the writer's two files stand for them. Whether a planted node of the writer's test lay on a face I did not look up.",
        "The numbers that scope_truth takes from files I did not open (walls.json, faults_of_depth.json, piece_and_line.json, line_lengths.json, positive_class.json): taken as scope_truth states them.",
        "The eleven surfaces, lumen in layer 0 and an axis that grows upward: no prototype has them.",
        "The order of the pieces shuffled (the test of bands and order): only the bands were tried.",
        "Whether truth.flipped is meant to copy or to give views; the memory of a left eye depends on it.",
        "The sizes of the network files as interchange.save writes them, and every size at 6 mm but the truth file of the stand-in.",
    ],
    "refused_by_a_safeguard": (
        "One command was refused: a removal of my own first log files, written with a shell variable in its path (`rm -f $A/*.time "
        "$A/*.log`), was stopped by a built-in safety check. I did not work round it. Thirteen stale files of 49 bytes each "
        "(`*.time`, holding the line that /usr/bin/time was not found) remain in attack_numbers/. And /usr/bin/time is not "
        "installed on this machine: time and peak memory were read by attack_numbers/timed.py from the kernel's count for the "
        "child process."
    ),
    "files": {
        "result": str(OUT),
        "folder": str(HERE),
        "scripts": ["probe_numbers.py", "probe_more.py", "probe_rounding.py", "timed.py", "run_all.sh", "run_more.sh", "write_result.py"],
        "number_files": sorted(p.name for p in HERE.glob("*.json")),
        "written_files_of_eye_6001": ["run_first/truth/eye6001.npz", "run_first/cells/eye6001.npz", "run_second/truth/eye6001.npz", "run_second/cells/eye6001.npz"],
    },
}
OUT.write_text(json.dumps(result, indent=1) + "\n")
print(result["written_utc"], OUT, OUT.stat().st_size)
for f in findings:
    print("-", f["severity"], "|", f["title"])
