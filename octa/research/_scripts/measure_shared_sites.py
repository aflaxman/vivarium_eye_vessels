"""Section 1.2: the tissue sites that hold a drawn vessel of each system, and what meets there.

At such a site the arterial node of the table either ends (a terminal) or passes (it has
children), and so does the venous node. This script counts the four cases per field:
two vessels passing (a crossing, or two vessels in one plexus edge), an arterial end on a
passing vein, a venous end on a passing artery, and two ends.

Usage: measure_shared_sites.py [SEED ...]; writes cache/shared_sites.json
"""

from __future__ import annotations

import json
import sys

import numpy as np

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN

CASES = ("both_pass", "arterial_end_on_passing_vein", "venous_end_on_passing_artery", "both_end")


def measure_eye(seed: int) -> dict:
    state, nodes = c.load(seed)
    a = c.node_arrays(nodes)
    n_sites = len(state["pts"])
    drawn = {}
    ends = {}
    for vessel_type in (ARTERY, VEIN):
        rows = np.flatnonzero((a["vtype"] == vessel_type) & (a["site"] >= 0))
        if len(np.unique(a["site"][rows])) != len(rows):
            raise ValueError("two nodes of one type at one site")
        drawn[vessel_type] = np.zeros(n_sites, bool)
        drawn[vessel_type][a["site"][rows]] = True
        ends[vessel_type] = np.zeros(n_sites, bool)
        ends[vessel_type][a["site"][rows]] = a["children"][rows] == 0
    shared = drawn[ARTERY] & drawn[VEIN]
    result: dict = {"seed": seed, "fields": {}}
    for name, field in c.fields(state["anat"]).items():
        here = shared & c.in_field(state["pts"], field)
        total = int(here.sum())
        counts = {
            "both_pass": int((here & ~ends[ARTERY] & ~ends[VEIN]).sum()),
            "arterial_end_on_passing_vein": int((here & ends[ARTERY] & ~ends[VEIN]).sum()),
            "venous_end_on_passing_artery": int((here & ~ends[ARTERY] & ends[VEIN]).sum()),
            "both_end": int((here & ends[ARTERY] & ends[VEIN]).sum()),
        }
        if sum(counts.values()) != total:
            raise ValueError("the four cases do not add up")
        result["fields"][name] = {
            "sites_with_a_vessel_of_each_system": total,
            **counts,
            **{f"share_{case}": counts[case] / total for case in CASES},
        }
    return result


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    eyes = [measure_eye(seed) for seed in seeds]
    record: dict = {"seeds": seeds, "eyes": eyes, "fields": {}}
    for name in eyes[0]["fields"]:
        record["fields"][name] = {
            key: c.spread([eye["fields"][name][key] for eye in eyes])
            for key in eyes[0]["fields"][name]
        }
        s = record["fields"][name]
        print(
            name,
            f"{s['sites_with_a_vessel_of_each_system']['mean']:.0f} shared sites:",
            ", ".join(
                f"{case} {100 * s['share_' + case]['mean']:.0f} % "
                f"({100 * s['share_' + case]['min']:.0f} to {100 * s['share_' + case]['max']:.0f})"
                for case in CASES
            ),
        )
    with open(c.CACHE / "shared_sites.json", "w") as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()
