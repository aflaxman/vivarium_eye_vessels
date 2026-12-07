"""Put the README of the volume maker together: its two written parts, the tables of the
number files between them, and the numbers of the second part from the summary file."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOLUMES = HERE.parents[1]
summary = json.loads((VOLUMES / "numbers_addendum_1" / "summary.json").read_text())
tables = (VOLUMES / "numbers_addendum_1" / "tables.md").read_text()
sets = [of_set["by_family"] for of_set in summary["sets"].values()]
FORMED = ("fixed", "random", "held")


def span(pairs, places=3, sign=False):
    low, high = min(p[0] for p in pairs), max(p[1] for p in pairs)
    form = f"{{:+.{places}f}}" if sign else f"{{:.{places}f}}"
    return form.format(low) if low == high else f"{form.format(low)} to {form.format(high)}"


def over(families, name):
    return [s[f]["ranges"][name] for s in sets for f in families if s[f]["ranges"][name]]


scans = lambda families: sum(s[f]["scans"] for s in sets for f in families)
rows = [json.loads(line) for line in (VOLUMES / "numbers_addendum_1" / "measure_eye6001.jsonl").read_text().splitlines() if line.strip()]
files = json.loads((VOLUMES / "numbers_addendum_1" / "checks_eyes_6001_6003_6005_q0_q1.json").read_text()) + json.loads((VOLUMES / "numbers_addendum_1" / "checks_eye_6006_q0_to_q5.json").read_text())
diffs = [r["checks"]["C1"]["largest_correlation_of_grain"] - r["checks"]["C1"]["largest_correlation_of_grain_in_the_wording_of_version_2"] for r in files if r["family"] in FORMED]
corners = summary["corners"]
crows = corners["rows"]
times = summary["time_memory_bytes"]
weights = [scan["file_bytes"] for row in rows for scan in row["scans"]]
asked = [r for r in crows if r["C2c_asked"]]
low_mean = min(z[0] for r in asked for z in r["C2c_zone_noise_mean_and_sd_over_the_chains"])
c2c_fail = [r for r in crows if not r["passes_by_part"]["C2c"]]
MIX = {"as_built": 40, "fixed": 40, "random": 76, "held": 48, "random_notail": 18}
assert sum(MIX.values()) == 222
mean_bytes = {
    family: sum(scan["file_bytes"] for row in rows if row["family"] == family for scan in row["scans"])
    / sum(len(row["scans"]) for row in rows if row["family"] == family)
    for family in MIX
}
cache_mb = sum(MIX[family] * mean_bytes[family] for family in MIX) / 1e6
fills = {
    "FORMED_SCANS": str(scans(FORMED)),
    "FORMED_FAILS": "none" if not summary["formed_scans_that_fail_a_check"] else json.dumps(summary["formed_scans_that_fail_a_check"]),
    "AS_BUILT_SCANS": str(scans(["as_built"])),
    "AS_BUILT_PASSES": "none" if not summary["as_built_scans_that_pass_a_check"] else json.dumps(summary["as_built_scans_that_pass_a_check"]),
    "AS_BUILT_C3II": span(over(["as_built"], "c3ii")),
    "AS_BUILT_C3I": str(sum(s["as_built"]["scans_that_pass_a_part"]["C3i"] for s in sets)),
    "C1_ABOVE": f"{-min(diffs):.4f} below and {max(diffs):.3f}",
    "C1_FIXED": span(over(["fixed"], "c1")),
    "C1_FIXED_V2": span(over(["fixed"], "c1_v2")),
    "C1_MOST": f"{max(p[1] for p in over(FORMED, 'c1')):.4f}",
    "C1_AT_G40": f"{min(corners['C1_at_G_40']):.4f} to {max(corners['C1_at_G_40']):.4f}",
    "C1_ROOM": f"{0.95 - max(corners['C1_at_G_40']):.3f} to {0.95 - min(corners['C1_at_G_40']):.3f}",
    "C2A_MOST": f"{max(p[1] for p in over(FORMED, 'c2a')):.3f}",
    "C2A_CORNER": span([[r["C2a_largest_rank_correlation_of_neighbours"]] * 2 for r in crows if r["numbers"]["noise_r"] == 0.9]),
    "C2B_MOST": f"{max(p[1] for p in over(FORMED, 'c2b')):.3f}",
    "C2B_CORNER": span([[r["C2b_largest_rank_correlation_three_apart"]] * 2 for r in crows if r["numbers"]["noise_r"] == 0.9]),
    "C2C_MEAN": span(over(["fixed", "random", "random_notail"], "c2c_mean")),
    "C2C_SD": span(over(["fixed", "random", "random_notail"], "c2c_sd")),
    "C2C_CORNER_LOW": f"{low_mean:.3f}",
    "C2C_CORNER_WORD": ("every corner that is asked stays within 10 %." if not c2c_fail else f"{len(c2c_fail)} corner volumes do not stay within 10 % (the table of the corners; DEPARTURES.md, part J)."),
    "TAIL_FIXED": span(over(["fixed"], "tail_label")),
    "TAIL_RANDOM": span(over(["random"], "tail_label")),
    "BYTE0_RANDOM": span(over(["random"], "byte_0")),
    "NOPIECE_FIXED": span(over(["fixed"], "no_piece")),
    "SECONDS_FURTHER": span([t["seconds_further_scan"] for t in times.values()], 1),
    "SECONDS_FIRST": span([t["seconds_first_scan"] for t in times.values()], 1),
    "PEAK": span([t["peak_mb"] for t in times.values()], 0),
    "FILE_BYTES": f"{min(weights):,} to {max(weights):,}",
    "CACHE_MB": f"{cache_mb:.0f}",
    "CACHE_WHOLE": f"{343 - 275 + cache_mb:.0f}",
    "SAME_BYTES": "yes for all five" if all(t["same_bytes_from_two_processes"] for t in times.values()) else "NO: " + json.dumps({f: t["same_bytes_from_two_processes"] for f, t in times.items()}),
    "PYTEST": sys.argv[1] if len(sys.argv) > 1 else "",
}
facts = json.loads((VOLUMES.parent / "followup" / "work" / "c2c_facts.json").read_text())
fills.update({name.upper(): value for name, value in facts.items()})
part2 = (HERE / "part2.md").read_text()
for name, value in fills.items():
    assert "@@" + name + "@@" in part2, name
    part2 = part2.replace("@@" + name + "@@", value)
assert "@@" not in part2, part2[part2.index("@@") : part2.index("@@") + 40]
(VOLUMES / "README.md").write_text((HERE / "part1.md").read_text() + tables + "\n" + part2)
fills["MEAN_BYTES"] = {family: round(value) for family, value in mean_bytes.items()}
fills["MIN_DIFF"] = min(diffs)
(HERE / "fills.json").write_text(json.dumps(fills, indent=1))
print(json.dumps(fills, indent=1))
