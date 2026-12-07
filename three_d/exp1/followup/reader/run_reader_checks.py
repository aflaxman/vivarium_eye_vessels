"""Make scans with the volume maker as it stands and hold them to the checks C1 to C4
twice: by ``reader_checks.py`` (written from addendum 1, B.5 and B.6) and by the maker's
own ``checks.py``. Eyes 6001 to 6006 only; a test eye is refused before a file is opened.

Usage: run_reader_checks.py OUT_JSON PLAN
PLAN is a list of items EYE:Q,Q,...:FAMILY,FAMILY,... joined by ';', and the word
'corner' in the place of the families makes the fixed family with r = 0.9, p = 1.75 (the
table changed in memory, as the maker's corners.py does it).
"""

from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
MAKER = Path(sys.argv[3]) if len(sys.argv) > 3 else EXP / "volumes"
sys.path.insert(0, str(MAKER))
sys.path.insert(0, str(HERE))

import checks  # noqa: E402  (the maker's)
import reader_checks as mine  # noqa: E402
import volumes  # noqa: E402
from vivarium_eye_vessels.octa import compose  # noqa: E402

NETWORKS = EXP.parents[1] / "octa" / "round3" / "combined" / "networks"
TRUTH = EXP / "harness" / "cache_few" / "truth"
TRIAL_EYES = (6001, 6002, 6003, 6004, 6005, 6006)


TUBE_FIELDS_OF_THE_FEW = (7001, 7006)


def prefix_of(number: int) -> Path:
    if number in TUBE_FIELDS_OF_THE_FEW:
        return EXP / "harness" / "cache_few" / "tubes" / f"field{number}"
    if number not in TRIAL_EYES:
        raise ValueError(f"eye {number} is not one of the trial eyes 6001 to 6006")
    return NETWORKS / f"eye{number}_3mm_fovea"


def side_by_side(own: dict[str, Any], theirs: dict[str, Any]) -> dict[str, Any]:
    """The numbers that the maker prints, each beside the reader's, and the largest
    difference."""
    c1, c2, c3, c4 = (theirs[name] for name in ("C1", "C2", "C3", "C4"))
    pairs: dict[str, tuple[Any, Any]] = {
        "C1 largest correlation of grain": (own["C1"]["largest"], c1["largest_correlation_of_grain"]),
        "C1 pairs read": (own["C1"]["pairs_read"], c1["pairs_read"]),
        "C1 in the wording of version 2": (
            own["C1"]["largest_in_the_wording_of_version_2"],
            c1["largest_correlation_of_grain_in_the_wording_of_version_2"],
        ),
        "C2a largest": (own["C2"]["a_largest"], c2["largest_rank_correlation_of_neighbours"]),
        "C2a pairs": (own["C2"]["a_pairs_read"], c2["pairs_of_neighbours_read"]),
        "C2b largest": (own["C2"]["b_largest"], c2["largest_rank_correlation_three_apart"]),
        "C2b pairs": (own["C2"]["b_pairs_read"], c2["pairs_three_apart_read"]),
        "C3i fullest inner": (own["C3"]["fullest_inner"], c3["fullest_inner_sample"]),
        "C3i least found": (own["C3"]["least_found"], c3["least_share_found"]),
        "C3ii voxels below": (own["C3"]["voxels_below"], c3["voxels_below_the_zones"]),
        "C3ii share exactly 0": (
            own["C3"]["share_below_exactly_0"],
            c3["below_the_zones_share_with_noise_exactly_0"],
        ),
    }
    for zone in (0, 1):
        a, b = own["C2"]["zone_noise"][zone], c2["zone_noise"][zone]
        pairs[f"C2c zone {zone} A-scans"] = (a["a_scans_read"], b["a_scans_read"])
        pairs[f"C2c zone {zone} mean over chain"] = (a["mean_over_chain"], b["mean_over_chain"])
        pairs[f"C2c zone {zone} sd over chain"] = (a["sd_over_chain"], b["sd_over_chain"])
    for number, form in enumerate(own["C4"]["forms"][2:]):
        other = c4["forms"][number]
        pairs[f"C4 form {number} marked"] = (form["voxels_marked"], other["voxels_marked_by_the_rule"])
        pairs[f"C4 form {number} dice"] = (
            form["dice_on_the_tail_label"],
            other["dice_of_the_rule_on_the_tail_label"],
        )
        pairs[f"C4 form {number} lift"] = (form["lift_of_l"], other["lift_of_l"])
    largest, where = 0.0, None
    table = {}
    for name, (a, b) in pairs.items():
        table[name] = [a, b]
        if a is None or b is None:
            if a is not b:
                largest, where = float("inf"), name
            continue
        gap = abs(float(a) - float(b))
        if gap > largest:
            largest, where = gap, name
    passes = {
        "C1": (own["C1"]["passes"], theirs["passes"]["C1"]),
        "C2": (own["C2"]["passes"], theirs["passes"]["C2"]),
        "C3": (own["C3"]["passes"], theirs["passes"]["C3"]),
        "C4": (own["C4"]["passes"], theirs["passes"]["C4"]),
        "C2a": (own["C2"]["passes_a"], c2["passes_a"]),
        "C2b": (own["C2"]["passes_b"], c2["passes_b"]),
        "C2c": (own["C2"]["passes_c"], c2["passes_c"]),
        "C3i": (own["C3"]["passes_i"], c3["passes_i"]),
        "C3ii": (own["C3"]["passes_ii"], c3["passes_ii"]),
    }
    return {
        "reader_then_maker": table,
        "largest_difference": largest,
        "largest_difference_in": where,
        "passes_reader_then_maker": {k: list(v) for k, v in passes.items()},
        "verdicts_agree": all(a == b for a, b in passes.values()),
    }


def main(out: str, plan: str) -> None:
    rows: list[dict[str, Any]] = []
    kept: Any = None
    for item in plan.split(";"):
        number_text, scans_text, families_text = item.split(":")
        number = int(number_text)
        started = time.time()
        if kept is None or kept.field != number:
            kept = None
            kept = volumes.open_eye(prefix_of(number), number)
        eye = kept
        scene = eye.scene
        rules = scene.preset.noise
        for rule, asked in zip(rules, mine.ZONES_OF_THE_PROTOCOL):
            assert (rule.scale, rule.cells_min, rule.cells_per_um) == (
                asked["scale_v"],
                asked["cells_min"],
                asked["cells_per_um"],
            ), "the preset's noise zones are not the protocol's"
        where = mine.geometry(
            [np.asarray(z.top_um, dtype=np.float64) for z in scene.zones],
            [np.asarray(z.bottom_um, dtype=np.float64) for z in scene.zones],
        )
        with np.load(TRUTH / f"field{number}.npz") as truth:
            klass, shown_of_truth = truth["klass"], truth["shown"]
        opened = round(time.time() - started, 2)
        for q in [int(v) for v in scans_text.split(",")]:
            seed = 100 * number + q
            fields = compose.zone_fields(scene, seed)
            chain = mine.chain_zone_noise(fields, where, rules, True)
            chain_only = mine.chain_zone_noise(fields, where, rules, False)
            for family in families_text.split(","):
                corner = family == "corner"
                if corner:
                    changed = copy.deepcopy(volumes.numbers())
                    changed["families"]["fixed"].update(
                        noise_anew=False, noise_r=0.9, noise_p=1.75
                    )
                    at = volumes.Eye(eye.field, eye.prefix, eye.scene, changed, eye.kept)
                    made = volumes.scan(at, "fixed", q)
                else:
                    made = volumes.scan(eye, family, q)
                physics = made.physics
                began = time.time()
                f = 1.0 if made.family == "as_built" else float(physics["f"])
                asked_c = made.family == "as_built" or physics.get("noise_family") == "laplace"
                own = {
                    "C1": mine.c1(made.flow, made.tail, made.tail_free, made.tail_label),
                    "C2": mine.c2(made.noise, f, where, chain, asked_c, chain_only),
                    "C3": mine.c3(made.noise, where),
                    "C4": mine.c4(made.signal, made.tail_label, klass, made.shown),
                }
                seconds_mine = round(time.time() - began, 2)
                began = time.time()
                theirs = checks.run(made, klass)
                seconds_theirs = round(time.time() - began, 2)
                beside = side_by_side(own, theirs)
                label_32 = (made.tail > made.flow) & (made.tail > 0)
                static = made.chain.get("zone_noise")
                row = {
                    "script": "followup/reader/run_reader_checks.py",
                    "maker": str(MAKER),
                    "eye": number,
                    "network": (
                        f"tube field {number} of harness/cache_few (generator [{number}, 0])"
                        if number in TUBE_FIELDS_OF_THE_FEW
                        else f"eye{number}_3mm_fovea (prototype, scene.legacy_network)"
                    ),
                    "q": q,
                    "family": made.family + (" at the corner r 0.9, p 1.75" if corner else ""),
                    "instrument_seed": physics["instrument_seed"],
                    "generator_seed": physics["generator_seed"],
                    "numbers": {
                        k: physics.get(k)
                        for k in ("W_um", "G_um", "m", "c_um", "D_um", "f", "composition", "noise_r", "noise_p")
                    },
                    "reader": own,
                    "beside_the_maker": beside,
                    "maker_passes": theirs["passes"],
                    "tail_label_differs_from_32_bit_parts_in_voxels": int(
                        (label_32 != made.tail_label).sum()
                    ),
                    "shown_of_the_scan_equals_the_truth_files": bool(
                        (made.shown == shown_of_truth).all()
                    ),
                    "chain_zone_noise_by_formula_against_static_noise": (
                        None
                        if static is None
                        else [float(np.abs(chain[z] - static[z]).max()) for z in (0, 1)]
                    ),
                    "digest_of_the_volume": volumes.digests(made)["volume"],
                    "seconds_scan": made.seconds,
                    "seconds_reader": seconds_mine,
                    "seconds_maker_checks": seconds_theirs,
                    "seconds_open_eye": opened,
                }
                rows.append(row)
                r, b = row["reader"], beside
                print(
                    number,
                    q,
                    row["family"],
                    "".join(
                        name + ("+" if a else "-") + ("" if a == m else "(maker differs)")
                        for name, (a, m) in b["passes_reader_then_maker"].items()
                    ),
                    "largest difference %.2e in %s" % (b["largest_difference"], b["largest_difference_in"]),
                    "C1 %s" % (None if r["C1"]["largest"] is None else round(r["C1"]["largest"], 4)),
                    "C2a %s b %s c %s"
                    % (
                        None if r["C2"]["a_largest"] is None else round(r["C2"]["a_largest"], 4),
                        None if r["C2"]["b_largest"] is None else round(r["C2"]["b_largest"], 4),
                        [
                            (round(z["mean_over_chain"], 4), round(z["sd_over_chain"], 4))
                            for z in r["C2"]["zone_noise"]
                        ],
                    ),
                    "C3i %.3f/%.3f ii %s"
                    % (r["C3"]["least_found"], r["C3"]["least_asked"], r["C3"]["share_below_exactly_0"]),
                    "C4 dice %.3f lift %+.4f" % (r["C4"]["most_dice"], r["C4"]["most_lift"]),
                    flush=True,
                )
                with open(out, "w") as handle:
                    json.dump(rows, handle, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
