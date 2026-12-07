"""Write the reader's result in full: followup/reader.json. Numbers that the reader's
scripts made are read from their files; the words are written here."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parent
E = R.parents[1]
P = str(E)


def load(name: str):
    return json.loads((R / name).read_text())


rows = load("checks_by_the_reader.json")
extra = load("checks_by_the_reader_extra.json")
tubes = load("checks_by_the_reader_tube_fields.json")
identity = load("identity_by_the_reader.json")
grain = (
    load("c1_at_long_grain.json")
    + load("c1_at_long_grain_other_numbers.json")
    + load("c1_at_long_grain_short_fade.json")
    + load("c1_at_long_grain_tube_fields.json")
)
scorers = load("two_scorers_by_the_reader.json")
planted_i = json.loads((R / "planted/i_cache_by_the_old_maker/gate_steps_on_the_planted_cache.json").read_text())
suites = json.loads(
    subprocess.run([sys.executable, "-B", str(R / "summarise_planted.py")], capture_output=True, text=True).stdout
)


def span(values, digits=4):
    values = [v for v in values if v is not None]
    return [round(min(values), digits), round(max(values), digits)] if values else None


by_family = {}
for name in ("as_built", "fixed", "random", "held", "random_notail", "fixed at the corner r 0.9, p 1.75"):
    of = [r for r in rows + extra if r["family"] == name]
    c = [r["reader"] for r in of]
    by_family[name] = {
        "scans": len(of),
        "which": sorted({f"eye {r['eye']} scan {r['q']}" for r in of}),
        "passes_C1_C2_C3_C4": [sum(1 for x in c if x[k]["passes"]) for k in ("C1", "C2", "C3", "C4")],
        "passes_C2a_C2b_C2c_C3i_C3ii": [
            sum(1 for x in c if x["C2"]["passes_a"]),
            sum(1 for x in c if x["C2"]["passes_b"]),
            sum(1 for x in c if x["C2"]["passes_c"]),
            sum(1 for x in c if x["C3"]["passes_i"]),
            sum(1 for x in c if x["C3"]["passes_ii"]),
        ],
        "C1_largest_correlation_of_grain": span([x["C1"]["largest"] for x in c]),
        "C1_pairs_read": span([x["C1"]["pairs_read"] for x in c], 0),
        "C2a_largest_rank_correlation_of_neighbours": span([x["C2"]["a_largest"] for x in c]),
        "C2b_largest_rank_correlation_three_apart": span([x["C2"]["b_largest"] for x in c]),
        "C2c_inner_zone_mean_and_sd_over_the_chains": [
            span([x["C2"]["zone_noise"][0]["mean_over_chain"] for x in c]),
            span([x["C2"]["zone_noise"][0]["sd_over_chain"] for x in c]),
        ],
        "C2c_outer_zone_mean_and_sd_over_the_chains": [
            span([x["C2"]["zone_noise"][1]["mean_over_chain"] for x in c]),
            span([x["C2"]["zone_noise"][1]["sd_over_chain"] for x in c]),
        ],
        "C3i_least_share_found_and_asked": [
            span([x["C3"]["least_found"] for x in c]),
            span([x["C3"]["least_asked"] for x in c]),
        ],
        "C3ii_share_below_the_zones_with_noise_exactly_0": span([x["C3"]["share_below_exactly_0"] for x in c]),
        "C4_dice_of_the_rule_on_the_tail_label": span([x["C4"]["most_dice"] for x in c]),
        "C4_lift_of_L": span([x["C4"]["most_lift"] for x in c]),
        "largest_difference_from_the_makers_own_checks_on_the_same_scan": max(
            r["beside_the_maker"]["largest_difference"] for r in of
        ),
        "verdicts_agree_with_the_makers": all(r["beside_the_maker"]["verdicts_agree"] for r in of),
    }

corner = [
    {
        "eye": r["eye"],
        "scan": r["q"],
        "instrument_seed": r["instrument_seed"],
        "generator": r["generator_seed"],
        "inner_zone_mean_and_sd_over_the_chains": [
            round(r["reader"]["C2"]["zone_noise"][0][k], 4) for k in ("mean_over_chain", "sd_over_chain")
        ],
        "outer_zone_mean_and_sd_over_the_chains": [
            round(r["reader"]["C2"]["zone_noise"][1][k], 4) for k in ("mean_over_chain", "sd_over_chain")
        ],
        "C2a": round(r["reader"]["C2"]["a_largest"], 4),
        "C2b": round(r["reader"]["C2"]["b_largest"], 4),
        "passes_C1_to_C4": all(r["reader"][k]["passes"] for k in ("C1", "C2", "C3", "C4")),
    }
    for r in rows
    if "corner" in r["family"]
]

FINDINGS = json.loads((R / "findings.json").read_text())
PARTS = json.loads((R / "parts.json").read_text())

result = {
    "result_file": f"{P}/followup/reader.json",
    "written_utc": subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True).stdout.strip(),
    "limits_of_every_number": PARTS["limits_of_every_number"],
    "verdict": PARTS["verdict"],
    "in_three_sentences": PARTS["in_three_sentences"],
    "findings": FINDINGS,
    "line_by_line_of_section_E": PARTS["line_by_line_of_section_E"],
    "nothing_of_version_2_that_the_addendum_removed_is_read": PARTS["removed_things"],
    "named_departures_and_the_readings_of_section_5": PARTS["named_departures"],
    "own_numbers": PARTS["own_numbers"],
    "own_numbers_by_family": by_family,
    "corner_r_0_9_p_1_75_fixed_numbers_otherwise_scan_0": corner,
    "tube_fields_by_the_readers_code": [
        {
            "field": r["eye"],
            "scan": r["q"],
            "family": r["family"],
            "instrument_seed": r["instrument_seed"],
            "noise_r_p": [round(r["numbers"]["noise_r"], 3), round(r["numbers"]["noise_p"], 3)],
            "C2c_outer_zone_mean_and_sd_over_the_chains": [
                round(r["reader"]["C2"]["zone_noise"][1][k], 4) for k in ("mean_over_chain", "sd_over_chain")
            ],
            "C2c_passes": r["reader"]["C2"]["passes_c"],
            "maker_agrees": r["beside_the_maker"]["verdicts_agree"],
        }
        for r in tubes
    ],
    "identity_of_B5_from_outside_the_makers_parts": identity,
    "C1_at_the_long_end_of_the_grain": [
        {
            "eye_or_field": g["eye"],
            "scan": g["q"],
            "family": g["family"],
            "generator": g["generator_seed"],
            "G_um_set": g["G_um_set"],
            "G_um_drawn": round(g["G_um_drawn"], 1),
            "other_numbers_set": g.get("other_numbers_set", {}),
            "numbers_of_the_scan": {k: (round(v, 2) if isinstance(v, float) else v) for k, v in g["numbers"].items()},
            "C1": round(g["C1_reader"], 4),
            "C1_by_the_makers_check": round(g["C1_maker"], 4),
            "passes": g["passes"],
        }
        for g in grain
    ],
    "planted_faults": PARTS["planted_faults"],
    "planted_faults_what_the_copies_tests_said": suites,
    "planted_cache_with_a_volume_of_the_old_maker": planted_i,
    "tests_run_by_the_reader": PARTS["tests_run"],
    "two_scorers": {
        "script": scorers["script"],
        "cache": scorers["cache"],
        "scans": len({(s["eye"], s["family"], s["q"]) for s in scorers["scans"]}),
        "kinds_of_answers": sorted({s["answers"] for s in scorers["scans"]}),
        "numbers_compared": scorers["numbers_compared"],
        "largest_difference": scorers["largest_difference"],
        "agree_to_1e-6": scorers["agree_to_1e-6"],
        "names_of_the_harness_alone": sorted({n for s in scorers["scans"] for n in s["names_of_the_harness_alone"]}),
        "names_of_the_second_scorer_alone": sorted(
            {n for s in scorers["scans"] for n in s["names_of_the_second_scorer_alone"]}
        ),
        "second_scorers_masks_are_the_truth_files": all(
            s["second_scorers_masks_are_the_truth_files"] for s in scorers["scans"]
        ),
    },
    "dry_run_against_section_D": PARTS["dry_run"],
    "test_eyes": PARTS["test_eyes"],
    "difference_of_the_four_scoring_files": PARTS["scoring_files"],
    "what_a_second_pair_of_eyes_would_ask": PARTS["second_pair_of_eyes"],
    "for_whoever_fixes_addendum_2": PARTS["for_addendum_2"],
    "checked": PARTS["checked"],
    "not_checked": PARTS["not_checked"],
    "refused_by_a_safeguard": PARTS["refused"],
    "files_of_the_reader": PARTS["files"],
    "digests_held": PARTS["digests"],
}
(E / "followup" / "reader.json").write_text(json.dumps(result, indent=1))
print("written", E / "followup" / "reader.json", len(json.dumps(result)), "bytes")
