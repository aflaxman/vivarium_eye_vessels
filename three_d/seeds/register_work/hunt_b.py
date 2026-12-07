"""Hunt B: the NAMES of files and folders of the whole scratch space that carry an eye or a seed number.
No file is opened.  Closed folders, their copies by name, and folders named eval are not entered."""
import json
import os
import re
from collections import defaultdict

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
OUT = S + "three_d/seeds/register_work/hunt_b_names.json"
SKIP = {".git", "node_modules", "venv", "venvs", "site-packages", "__pycache__", "tmp", "round3", "eval", "exp1_kept",
        "depth_forms", "answers_own", "test_answers_own", "cache_few", "runs_trial", "kept_for_the_record",
        ".tox", ".mypy_cache", ".pytest_cache", "dist-info", "egg-info"}
PATTERNS = [
    ("eye", re.compile(r"(?i)(?<![a-z])eyes?_?(\d{1,12})(?!\d)")),
    ("seed", re.compile(r"(?i)(?<![a-z])seeds?_?(\d{1,12})(?!\d)")),
    ("e_id", re.compile(r"(?<![A-Za-z0-9])e(\d{4,6})_[af]")),
    ("field_name", re.compile(r"(?<![0-9A-Za-z])(\d{2,6})_(?:fovea|disc|temporal)")),
    ("design_eye", re.compile(r"(?:mesh|units|growth|lobules|sprouts|fitted|trees|combined)_(\d{2,6})(?![0-9])")),
    ("tube", re.compile(r"(?i)tubes?_?(?:field_?)?(\d{3,6})(?!\d)")),
]


def skip_dir(folder: str, name: str) -> bool:
    if name in SKIP or name.endswith((".dist-info", ".egg-info")):
        return True
    parent = os.path.basename(folder)
    if name == "data" and parent == "octa":
        return True
    if name in ("cache", "runs") and parent == "harness":
        return True
    return False


names: dict[str, dict[str, dict[int, str]]] = defaultdict(lambda: defaultdict(dict))
count = 0
for folder, dirs, files in os.walk(S):
    dirs[:] = [d for d in dirs if not skip_dir(folder, d)]
    rel = folder[len(S):]
    parts = rel.split("/") if rel else []
    if parts and parts[0] in ("octa", "three_d", "wt"):
        area = "/".join(parts[:2])
    else:
        area = parts[0] if parts else "."
    for name in dirs + files:
        count += 1
        if name == "rules_trial.log":
            continue
        for label, pattern in PATTERNS:
            for found in pattern.finditer(name):
                number = int(found.group(1))
                names[area][label].setdefault(number, os.path.join(rel, name))
json.dump({a: {l: {str(n): p for n, p in sorted(d.items())} for l, d in v.items()} for a, v in names.items()},
          open(OUT, "w"), indent=0)
print("names read", count, "areas", len(names))
