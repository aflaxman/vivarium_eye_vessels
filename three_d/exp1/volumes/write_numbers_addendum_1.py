"""The tables of the README's section on the numbers of the second pass, from the number
files that ``run_second_pass.sh`` wrote into ``numbers_addendum_1/``: nothing is computed
here but ranges over scans. Writes ``numbers_addendum_1/tables.md`` and
``numbers_addendum_1/summary.json``.

Usage: write_numbers_addendum_1.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
OUT = HERE / "numbers_addendum_1"
FAMILIES = ("as_built", "fixed", "random", "held", "random_notail")
FORMED = ("fixed", "random", "held")
CHECKS = ("C1", "C2", "C3", "C4")
PARTS = ("C2a", "C2b", "C2c", "C3i", "C3ii")
SETS = (
    (
        "checks_eyes_6001_6003_6005_q0_q1.json",
        "eyes 6001, 6003 and 6005, scans 0 and 1 (instrument seeds 100 e + q)",
    ),
    ("checks_eye_6006_q0_to_q5.json", "eye 6006, scans 0 to 5 (seeds 600600 to 600605)"),
)


def said(value: Any, places: int = 3) -> str:
    if value is None:
        return "none"
    if isinstance(value, bool):
        return "pass" if value else "FAIL"
    if isinstance(value, float):
        return f"{value:.{places}f}"
    return str(value)


def span(values: list[Any], places: int = 3) -> str:
    known = [value for value in values if value is not None]
    if not known:
        return "none read"
    low, high = min(known), max(known)
    text = (
        said(low, places) if low == high else f"{said(low, places)} to {said(high, places)}"
    )
    return text + (" (none read in some)" if len(known) < len(values) else "")


def numbers_of(row: dict[str, Any]) -> dict[str, Any]:
    """The numbers of one scan that the tables hold."""
    c1, c2, c3, c4 = (row["checks"][name] for name in CHECKS)
    zones = c2["zone_noise"]
    return {
        "c1": c1["largest_correlation_of_grain"],
        "c1_pairs": c1["pairs_read"],
        "c1_v2": c1["largest_correlation_of_grain_in_the_wording_of_version_2"],
        "c1_tail": c1["largest_correlation_of_tail"],
        "c2a": c2["largest_rank_correlation_of_neighbours"],
        "c2a_pairs": c2["pairs_of_neighbours_read"],
        "c2b": c2["largest_rank_correlation_three_apart"],
        "c2b_pairs": c2["pairs_three_apart_read"],
        "c2a_by_centre": c2[
            "largest_rank_correlation_of_neighbours_by_the_centre_of_a_voxel"
        ],
        "c2c_mean": [zone["mean_over_chain"] for zone in zones],
        "c2c_sd": [zone["sd_over_chain"] for zone in zones],
        "c2c_asked": c2["zone_noise_asked"],
        "c3i": c3["least_share_found"],
        "c3i_asked": c3["least_share_asked"],
        "c3ii": c3["below_the_zones_share_with_noise_exactly_0"],
        "c3_voxels_below": c3["voxels_below_the_zones"],
        "c4_dice": c4["dice_of_the_rule_on_the_tail_label"],
        "c4_lift": c4["lift_of_l"],
        "tail_label": row["counts"]["voxels_with_tail_label"] / 1478656,
        "byte_0": row["counts"]["voxels_of_byte_0"] / 1478656,
        "no_piece": row["counts"]["share_of_gathered_signal_in_sources_without_a_piece"],
    }


def by_family(rows: list[dict[str, Any]]) -> dict[str, Any]:
    found: dict[str, Any] = {}
    for family in FAMILIES:
        of_family = [row for row in rows if row["family"] == family]
        if not of_family:
            continue
        numbers = [numbers_of(row) for row in of_family]
        ranges: dict[str, Any] = {}
        for name in numbers[0]:
            values = [number[name] for number in numbers]
            flat = [
                v for value in values for v in (value if isinstance(value, list) else [value])
            ]
            known = [v for v in flat if v is not None and not isinstance(v, bool)]
            ranges[name] = [min(known), max(known)] if known else None
        found[family] = {
            "scans": len(of_family),
            "scans_that_pass": {
                check: sum(bool(row["passes"][check]) for row in of_family)
                for check in CHECKS
            },
            "scans_that_pass_a_part": {
                part: sum(bool(row["passes_by_part"][part]) for row in of_family)
                for part in PARTS
            },
            "ranges": ranges,
        }
    return found


def table_by_family(summary: dict[str, Any]) -> list[str]:
    lines = [
        "| family | scans | C1: largest correlation of the grain where the tail label is 1 in "
        "both (limit 0.95) | C1 beside: version 2's wording; the tail itself | C2 (a): largest "
        "rank correlation of neighbours (limit 0.85) | C2 (b): three apart (limit 0.5) | C2 "
        "(c): largest noise of a zone over the chain's, mean; SD (within 10 %) | C3 (i): least "
        "share of a sample with noise; share asked | C3 (ii): voxels below the zones with noise "
        "exactly 0 (limit 0.10) | C4: Dice of the rule on the tail label (limit 0.5) | C4: lift "
        "of L by the rule (limit 0.05) | scans that pass C1, C2, C3, C4 |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for family, of_family in summary.items():
        r, n = of_family["ranges"], of_family["scans"]
        passed = of_family["scans_that_pass"]
        parts = of_family["scans_that_pass_a_part"]

        def of(name: str, places: int = 3) -> str:
            return "none read" if r[name] is None else span(list(r[name]), places)

        asked = (
            ""
            if family in ("as_built", "fixed", "random", "random_notail")
            else (" (printed, not asked)")
        )
        lines.append(
            f"| `{family}` | {n} | {of('c1', 4)} | {of('c1_v2')}; {of('c1_tail')} | "
            f"{of('c2a')} ((a) passes in {parts['C2a']}) | {of('c2b')} ((b) passes in "
            f"{parts['C2b']}) | {of('c2c_mean')}; {of('c2c_sd')}{asked} ((c) passes in "
            f"{parts['C2c']}) | {of('c3i')}; {of('c3i_asked')} ((i) passes in {parts['C3i']}) "
            f"| {of('c3ii')} ((ii) passes in {parts['C3ii']}) | {of('c4_dice')} | "
            f"{span(list(r['c4_lift']), 3)} | "
            + ", ".join(f"{passed[check]} of {n}" for check in CHECKS)
            + " |"
        )
    return lines


def table_of_counts(summary: dict[str, Any]) -> list[str]:
    lines = [
        "| family | scans | voxels with the tail label | bytes equal to 0 | gathered signal in "
        "sources without a piece in reach | voxels below the zones a scan |",
        "|---|---|---|---|---|---|",
    ]
    for family, of_family in summary.items():
        r = of_family["ranges"]

        def of(name: str, places: int = 3) -> str:
            return "-" if r[name] is None else span(list(r[name]), places)

        lines.append(
            f"| `{family}` | {of_family['scans']} | {of('tail_label')} | {of('byte_0')} | "
            f"{of('no_piece')} | {of('c3_voxels_below', 0)} |"
        )
    return lines


def table_by_scan(rows: list[dict[str, Any]]) -> list[str]:
    lines = [
        "| eye | q | family | W | G | m | c | D | f | composition | r | p | C1 | C2 a, b, c | "
        "C3 i, ii | C4 | C1 grain | C1 v2 wording | C1 tail itself | C2 (a) | C2 (b) | C2 (c) "
        "mean, SD by zone | C3 (i) | C3 (ii) | C4 Dice | C4 lift | tail label | byte 0 |",
        "|" + "---|" * 28,
    ]
    for row in rows:
        physics, n = row["physics"], numbers_of(row)

        def of(name: str, places: int = 1) -> str:
            value = physics.get(name)
            return "-" if value is None else said(value, places)

        by_part = row["passes_by_part"]
        zones = "; ".join(
            f"{mean:.3f}, {sd:.3f}" for mean, sd in zip(n["c2c_mean"], n["c2c_sd"])
        )
        lines.append(
            f"| {row['eye']} | {row['q']} | `{row['family']}` | {of('W_um')} | {of('G_um')} | "
            f"{of('m', 2)} | {of('c_um')} | {of('D_um')} | {of('f', 2)} | "
            f"{physics['composition']} | {of('noise_r', 2)} | {of('noise_p', 2)} | "
            f"{said(row['passes']['C1'])} | {said(row['passes']['C2'])}: "
            f"{said(by_part['C2a'])}, {said(by_part['C2b'])}, {said(by_part['C2c'])} | "
            f"{said(row['passes']['C3'])}: {said(by_part['C3i'])}, {said(by_part['C3ii'])} | "
            f"{said(row['passes']['C4'])} | {said(n['c1'], 4)} | {said(n['c1_v2'])} | "
            f"{said(n['c1_tail'])} | {said(n['c2a'])} | {said(n['c2b'])} | {zones} | "
            f"{said(n['c3i'])} / {said(n['c3i_asked'])} | {said(n['c3ii'])} | "
            f"{said(n['c4_dice'])} | {n['c4_lift']:+.3f} | {said(n['tail_label'])} | "
            f"{said(n['byte_0'])} |"
        )
    return lines


def table_of_corners(rows: list[dict[str, Any]]) -> list[str]:
    lines = [
        "| family | W | G | m | c | D | f | composition | r | p | C1 | C2 a, b, c | C3 i, ii | "
        "C4 | C1 grain | C1 v2 wording | C2 (a) | C2 (b) | C2 (c) mean, SD by zone | C3 (i) | "
        "C3 (ii) | C4 Dice | C4 lift | tail label | byte 0 |",
        "|" + "---|" * 25,
    ]
    for row in rows:
        numbers, by_part = row["numbers"], row["passes_by_part"]

        def of(name: str, places: int = 1) -> str:
            value = numbers.get(name)
            return "-" if value is None else said(value, places)

        zones = "; ".join(
            f"{mean:.3f}, {sd:.3f}"
            for mean, sd in row["C2c_zone_noise_mean_and_sd_over_the_chains"]
        )
        lines.append(
            f"| `{row['family']}` | {of('W_um')} | {of('G_um')} | {of('m', 2)} | {of('c_um')} "
            f"| {of('D_um')} | {of('f', 2)} | {numbers['composition']} | {of('noise_r', 2)} | "
            f"{of('noise_p', 2)} | {said(row['passes']['C1'])} | {said(row['passes']['C2'])}: "
            f"{said(by_part['C2a'])}, {said(by_part['C2b'])}, {said(by_part['C2c'])} | "
            f"{said(row['passes']['C3'])}: {said(by_part['C3i'])}, {said(by_part['C3ii'])} | "
            f"{said(row['passes']['C4'])} | {said(row['C1_largest_correlation_of_grain'], 4)} | "
            f"{said(row['C1_in_the_wording_of_version_2'], 4)} | "
            f"{said(row['C2a_largest_rank_correlation_of_neighbours'])} | "
            f"{said(row['C2b_largest_rank_correlation_three_apart'])} | {zones} | "
            f"{said(row['C3i_least_share'])} / {said(row['C3i_asked'])} | "
            f"{said(row['C3ii_share_below_the_zones_with_noise_exactly_0'])} | "
            f"{said(row['C4_dice_on_tail'])} | {row['C4_lift_of_l']:+.3f} | "
            f"{said(row['share_of_voxels_with_the_tail_label'])} | "
            f"{said(row['share_of_bytes_0'])} |"
        )
    return lines


def measured(path: Path) -> tuple[list[str], dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    lines = [
        "| family | seconds to open the eye | seconds of the first scan of the field | seconds "
        "of a further scan | peak memory after two scans, MB | bytes of a file (12.5) | the "
        "same file from two processes |",
        "|---|---|---|---|---|---|---|",
    ]
    summary: dict[str, Any] = {}
    for family in FAMILIES:
        of_family = [row for row in rows if row["family"] == family]
        if not of_family:
            continue
        first = [row["scans"][0]["seconds"] for row in of_family]
        further = [scan["seconds"] for row in of_family for scan in row["scans"][1:]]
        peak = [row["scans"][-1]["peak_mb_so_far"] for row in of_family]
        weight = [scan["file_bytes"] for row in of_family for scan in row["scans"]]
        opened = [row["seconds_open_eye"] for row in of_family]
        digests = [
            tuple(
                (scan["file_sha256"], scan["volume"], scan["tail_free"])
                for scan in row["scans"]
            )
            for row in of_family
        ]
        same = len(of_family) > 1 and all(digest == digests[0] for digest in digests)
        summary[family] = {
            "processes": len(of_family),
            "seconds_open_eye": [min(opened), max(opened)],
            "seconds_first_scan": [min(first), max(first)],
            "seconds_further_scan": [min(further), max(further)],
            "peak_mb": [min(peak), max(peak)],
            "file_bytes": [min(weight), max(weight)],
            "same_bytes_from_two_processes": same,
            "file_sha256_q0_q1": [scan["file_sha256"] for scan in of_family[0]["scans"]],
            "maker_sha256": sorted(
                {scan["maker_sha256"] for row in of_family for scan in row["scans"]}
            ),
        }
        lines.append(
            f"| `{family}` | {span(opened, 1)} | {span(first, 1)} | {span(further, 1)} | "
            f"{span(peak, 0)} | {span(weight)} | {'yes' if same else 'NO'} "
            f"({len(of_family)} processes, scans 0 and 1) |"
        )
    return lines, summary


def main() -> None:
    text: list[str] = []
    summary: dict[str, Any] = {"script": "volumes/write_numbers_addendum_1.py", "sets": {}}
    every = []
    for name, what in SETS:
        path = OUT / name
        if not path.exists():
            continue
        rows = json.loads(path.read_text())
        every += rows
        of_set = by_family(rows)
        summary["sets"][name] = {"what": what, "by_family": of_set}
        text += [f"**{what}; `run_checks.py`, file `numbers_addendum_1/{name}`.**", ""]
        text += table_by_family(of_set) + [""]
        text += [
            "Counts of the same scans, as shares of the 1,478,656 voxels of a volume:",
            "",
        ]
        text += table_of_counts(of_set) + [""]
    if every:
        summary["formed_scans_that_fail_a_check"] = [
            [row["eye"], row["q"], row["family"], check]
            for row in every
            for check in CHECKS
            if row["family"] in FORMED and not row["passes"][check]
        ]
        summary["scans_without_tails_that_fail_a_check"] = [
            [row["eye"], row["q"], row["family"], check]
            for row in every
            for check in CHECKS
            if row["family"] == "random_notail" and not row["passes"][check]
        ]
        summary["as_built_scans_that_pass_a_check"] = [
            [row["eye"], row["q"], check]
            for row in every
            for check in CHECKS
            if row["family"] == "as_built" and row["passes"][check]
        ]
        summary["as_built_scans_that_pass_C3_ii"] = [
            [row["eye"], row["q"]]
            for row in every
            if row["family"] == "as_built" and row["passes_by_part"]["C3ii"]
        ]
        summary["digests_of_the_volumes"] = {
            f"{row['family']}/field{row['eye']}_q{row['q']}": row["digests"]["volume"]
            for row in every
        }
        summary["maker_sha256_of_the_scans"] = sorted(
            {row["physics"]["maker_sha256"] for row in every}
        )
        text += ["**Scan by scan** (W, G, c and D in um).", ""] + table_by_scan(every) + [""]
    corners = OUT / "corners_eye6001_q0.json"
    if corners.exists():
        rows = json.loads(corners.read_text())
        summary["corners"] = {
            "volumes": len(rows),
            "volumes_that_fail_a_check": [
                [row["family"], row["corner"], check]
                for row in rows
                for check in CHECKS
                if not row["passes"][check]
            ],
            "C1_range": [
                min(row["C1_largest_correlation_of_grain"] for row in rows),
                max(row["C1_largest_correlation_of_grain"] for row in rows),
            ],
            "C1_at_G_40": sorted(
                round(row["C1_largest_correlation_of_grain"], 4)
                for row in rows
                if row["numbers"]["G_um"] == 40.0
            ),
            "C2a_range": [
                min(row["C2a_largest_rank_correlation_of_neighbours"] for row in rows),
                max(row["C2a_largest_rank_correlation_of_neighbours"] for row in rows),
            ],
            "C2b_range": [
                min(row["C2b_largest_rank_correlation_three_apart"] for row in rows),
                max(row["C2b_largest_rank_correlation_three_apart"] for row in rows),
            ],
            "C4_dice_range": [
                min(row["C4_dice_on_tail"] for row in rows),
                max(row["C4_dice_on_tail"] for row in rows),
            ],
            "C4_lift_range": [
                min(row["C4_lift_of_l"] for row in rows),
                max(row["C4_lift_of_l"] for row in rows),
            ],
            "rows": rows,
        }
        text += [
            "**The corners of the new ranges; eye 6001, scan 0 (seed 600100); `corners.py`, "
            "file `numbers_addendum_1/corners_eye6001_q0.json`.**",
            "",
        ]
        text += table_of_corners(rows) + [""]
    times = OUT / "measure_eye6001.jsonl"
    if times.exists():
        lines, of_times = measured(times)
        summary["time_memory_bytes"] = of_times
        text += [
            "**Time, memory, bytes; eye 6001, scans 0 and 1; `measure.py`, file "
            "`numbers_addendum_1/measure_eye6001.jsonl`.**",
            "",
        ]
        text += lines + [""]
    (OUT / "tables.md").write_text("\n".join(text))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    print(f"{len(every)} scans, tables.md {len(text)} lines")


if __name__ == "__main__":
    main()
