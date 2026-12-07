"""Print what the gate says of the checks C1 to C5 (step 8 and 8b). Reads JSON only."""
import json
import sys

with open(sys.argv[1]) as handle:
    gate = json.load(handle)
print("passes:", gate["passes"], "| few_volumes_only:", gate["few_volumes_only"], "| what:", gate["what"])
step = gate["steps"]["8 C1 to C5 on eye 6006"]
for key in (
    "passes",
    "scans",
    "passes_by_family_and_check",
    "fixed_random_held_pass_C1_to_C4",
    "fixed_random_held_read_a_pair_in_every_scan",
    "as_built_fails_in_every_scan",
    "the_first_half_of_C3_alone_would_pass_as_built_in_scans",
    "C5",
):
    print(key, "->", json.dumps(step[key])[:700])
step = gate["steps"]["8b C1 to C4 on the first random and held scan with r = 0"]
print("8b ->", json.dumps(step)[:900])
