"""After the runs: is everything that this task may not change as it was at its start?

    python -I check_untouched.py

Against out/state_before/ (written before the first run): the checksum of every file of the 26 sets; of the
harness's code, splits and test tables; the lists of eval/runs/, eval/runs_dev/ and eval/weights/. Expected to
have changed: eval/results_dev.md and .json (written again by every --dev call, by design) and, after
fill_protocol.py, eval/protocol.md. New files in runs_dev/ and weights/ must all be of a tag r2_*. Also: every
new record is of the development mode and names no test image, and no weights file of a network that saw a
real label exists (all are from runs on simulated pictures). Writes out/check_untouched.json; reads only.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
HERE = OCTA / "round2" / "judging" / "transfer"
BEFORE = HERE / "out" / "state_before"
EVAL = OCTA / "eval"
SETS = OCTA / "round2" / "judging" / "sets"
TEST_IDS = {"giarratano": {str(i) for i in range(31, 56)}, "octa500_3m": {str(i) for i in range(10451, 10501)}}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    out: dict = {}
    changed, gone = [], []
    lines = (BEFORE / "sets.sha256").read_text().splitlines()
    for line in lines:
        digest, name = line.split(None, 1)
        p = SETS / name.strip()
        if not p.exists():
            gone.append(name)
        elif sha(p) != digest:
            changed.append(name)
    now = sorted(str(p.relative_to(SETS)) for d in SETS.glob("r2_*") for p in d.rglob("*") if p.is_file())
    out["sets"] = {"files_before": len(lines), "files_now": len(now), "changed": changed, "gone": gone, "new": sorted(set(now) - {l.split(None, 1)[1].strip() for l in lines})}
    changed = []
    for line in (BEFORE / "harness.sha256").read_text().splitlines():
        digest, name = line.split(None, 1)
        if sha(EVAL / name.strip()) != digest:
            changed.append(name.strip())
    out["harness_files_changed"] = changed
    for folder in ("runs", "runs_dev", "weights"):
        before = set((BEFORE / f"{folder}.list").read_text().split())
        now_ = {p.name for p in (EVAL / folder).iterdir()}
        new = sorted(now_ - before)
        out[folder] = {"before": len(before), "now": len(now_), "gone": sorted(before - now_), "new": len(new),
                       "new_not_of_this_task": [n for n in new if not (n.startswith("dev__sim__r2_") or n.startswith("r2_"))]}
    bad = []
    n = 0
    for p in sorted((EVAL / "runs_dev").glob("dev__sim__r2_*.json")):
        rec = json.loads(p.read_text())
        n += 1
        ids = {r["sid"] for r in rec["per_image"]}
        if rec.get("stage") != "simulated_dev" or ids & TEST_IDS.get(rec["test_set"], set()) or any(i.startswith("test_") for i in ids) or "no real label" not in rec.get("train_source", ""):
            bad.append(p.name)
        if rec["test_set"].startswith("rose1") and not all(i.startswith("train_") and 1 <= int(i.split("_")[1]) <= 30 for i in ids):
            bad.append(p.name + " (ids)")
    out["records_of_this_task"] = {"n": n, "not_development_or_with_a_test_image": bad}
    out["test_mode_records_of_this_task"] = sorted(p.name for p in (EVAL / "runs").glob("*r2_*"))
    (HERE / "out" / "check_untouched.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    ok = (not out["sets"]["changed"] and not out["sets"]["gone"] and not out["sets"]["new"] and not out["runs"]["new"] and not out["runs"]["gone"] and not out["runs_dev"]["gone"]
          and not out["weights"]["gone"] and not out["runs_dev"]["new_not_of_this_task"] and not out["weights"]["new_not_of_this_task"] and not bad and not out["test_mode_records_of_this_task"]
          and set(changed) <= {"results_dev.md", "results_dev.json", "protocol.md"})
    print("UNTOUCHED but for what the harness writes by design" if ok else "SOMETHING CHANGED: see above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
