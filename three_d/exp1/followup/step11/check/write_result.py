"""Write check.json: the result of the check of the mend of step 11, in full."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

S = Path(__file__).resolve().parent.parent
C = S / "check"
E = S.parent.parent
H = E / "harness"
now = time.strftime("%H:%M", time.gmtime())


def lines(path: Path) -> dict[str, str]:
    found = {}
    for line in path.read_text().splitlines():
        if line and not line.startswith("#"):
            digest, name = line.split("  ", 1)
            found[name] = digest
    return found


before, mend = lines(S / "digests_before.txt"), lines(S / "digests_of_the_mend.txt")
own = subprocess.run(
    ["sha256sum", str(S / "digests_of_the_mend.txt")], capture_output=True, text=True
).stdout.split()[0]
counts: dict[str, int] = {}
for part in ("cuts_0_1", "cuts_2_3", "cuts_4_5_6"):
    for key, value in json.loads((C / f"every_combination_{part}.json").read_text())["sweep"][
        "counts"
    ].items():
        counts[key] = counts.get(key, 0) + value
faults = json.loads((C / "planted_faults.json").read_text())["faults"]
each = {
    name: {
        "what": fault["what"],
        "changes_which_runs_are_planned": fault["changes_which_runs_are_made"],
        "file": fault["file"],
        "tests_run": fault["tests_run"],
        "noticed_by_a_test_of_the_builder": fault["noticed_by_a_test_of_the_mend"],
        "tests_that_failed": fault["tests_that_failed"],
        "my_own_check": fault["quick"],
    }
    for name, fault in faults.items()
}
changed = ["DEPARTURES.md", "README.md", "run_queue.py"]
kept = ["rules.py", "scores.py", "scores_second.py", "evaluate.py", "train.py", "nets.py"]
kept += ["data.py", "places.py", "freeze.py", "progress.py"]
digests = [
    f"{name} (mended): {mend[name]}; in the harness as it stands: {before[name]}"
    for name in changed
]
new = "test_step_11_at_the_steps_of_the_row.py"
digests.append(f"{new} (new): {mend[new]}; not in the harness")
digests += [
    f"{name} (unchanged, the same in the harness and in the copy): {mend[name]}"
    for name in kept
]
digests.append(f"digests_of_the_mend.txt itself (4 lines, a comment line, 46 lines): {own}")
digests.append(
    "the builder's files, unchanged by me: the_mend.diff "
    "e03b0feae313095efddadc765f0c21a6554f5188913f18450d0c0f2ee8ae23d5; digests_before.txt "
    "54bd2ca4d5fdfbef312aac63efcc9f23ed59fbbcfc5d6fb765f93b9aced728ff; digests_after.txt "
    "5abba5cd7fa5986a780801036e4d203a2117c1547e452d37b55097289290fa2b"
)
texts = json.loads((C / "result_texts.json").read_text())
result = {
    "result_file": str(S / "check.json"),
    "written": f"{now} UTC on 5 December 2026",
    **texts,
    "digest_file": str(S / "digests_of_the_mend.txt"),
    "digests": digests,
    "every_combination_counts": counts,
    "planted_faults_each": each,
    "files_of_the_check": {
        "the rule and the 227,584 combinations": str(C / "every_combination.py"),
        "its three parts": [
            str(C / f"every_combination_{part}.json")
            for part in ("cuts_0_1", "cuts_2_3", "cuts_4_5_6")
        ],
        "the other words and the short form": [
            str(C / "quick.py"),
            str(C / "other_words_on_the_mended_copy.json"),
        ],
        "steps 1 to 10": [str(path) for path in sorted(C.glob("steps_1_to_10*"))],
        "the planted faults": [
            str(C / "plant_faults.py"),
            str(C / "planted_faults.json"),
            str(C / "planted_faults.log"),
        ],
        "the tests": str(C / "tests.log"),
        "my diffs": [str(path) for path in sorted(C.glob("my_diff_*.diff"))],
        "my copies": [str(C / "tree" / "harness"), str(C / "tree_as_it_stands" / "harness")],
    },
}
(S / "check.json").write_text(json.dumps(result, indent=1))
print(len(json.dumps(result)), "bytes;", len(digests), "digests;", own)
sys.exit(0)
