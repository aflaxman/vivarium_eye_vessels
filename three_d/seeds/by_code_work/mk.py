"""Helpers of the part scripts: an entry and its sources, and the roots of the trees."""

import json
from pathlib import Path

R = "/home/user/vivarium_eye_vessels"
S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
SRC = R + "/src/vivarium_eye_vessels"
MP = S + "/wt/merge_port"
TV = S + "/wt/truth_volume"
X1 = S + "/three_d/exp1"
X2 = S + "/three_d/exp2_options"
OCTA = S + "/octa"
RUNS = S + "/octa/tools/wf/RUNS.md"
CACHE = "/root/.cache/vivarium_eye_vessels"
HERE = Path(__file__).resolve().parent


def E(numbers, frm, to, kind, done, use, sources, note=""):
    return {
        "numbers": numbers,
        "from": frm,
        "to": to,
        "kind": kind,
        "done": done,
        "use": use,
        "sources": [{"path": p, "line": l, "words": w} for p, l, w in sources],
        "note": note,
    }


def write(name, entries, **extra):
    held = {"entries": entries, **extra}
    (HERE / name).write_text(json.dumps(held, indent=1, ensure_ascii=False) + "\n")
    print(name, len(entries), "entries")
