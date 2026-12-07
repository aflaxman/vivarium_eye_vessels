"""Hunt A: every whole number that follows a seed word in the files open to the sweep.
Writes register_work/hunt_a_long_hits.json: a list of [number, word, path, line].  Reads only; opens no
picture, array or score file; skips the closed folders and their copies."""
import json
import os
import re
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = "/home/user/vivarium_eye_vessels/"
OUT = S + "three_d/seeds/register_work/"
ROOTS = [
    R + "src", R + "tests", R + "docs", R + "README.rst", R + "CHANGELOG.rst", R + "CLAUDE.md", R + "setup.py",
    S + "wt/merge_port/src", S + "wt/merge_port/tests", S + "wt/merge_port/docs", S + "wt/merge_port/README.rst",
    S + "wt/merge_port/CHANGELOG.rst", S + "wt/merge_port/CLAUDE.md",
    S + "wt/truth_volume/src", S + "wt/truth_volume/tests", S + "wt/truth_volume/docs", S + "wt/truth_volume/README.rst",
    S + "wt/truth_volume/CHANGELOG.rst", S + "wt/truth_volume/CLAUDE.md",
    S + "octa/tools/wf",
    S + "three_d/exp1", S + "three_d/exp2_options", S + "three_d/spec_truth", S + "three_d/design_t",
    S + "three_d/design_u", S + "three_d/judge", S + "three_d/pictures", S + "three_d/scope", S + "three_d/verify",
    S + "three_d/lit_tasks",
    S + "octa/design", S + "octa/pilot", S + "octa/grader", S + "octa/macula", S + "octa/twigs", S + "octa/continuity",
    S + "octa/forms", S + "octa/round2",
    S + "deck_brief/project/slides", S + "deck_brief/pics/code",
]
if len(sys.argv) > 1:
    ROOTS = sys.argv[1:]
TYPES = (".py", ".md", ".json", ".txt", ".sh", ".js", ".html", ".yaml", ".rst")
SKIP_DIRS = {"venv", "venvs", "node_modules", ".git", "tmp", "site-packages", "__pycache__",
             "answers_own", "test_answers_own", "exp1_kept", "depth_forms", "cache_few", "runs_trial",
             "kept_for_the_record"}
CLOSED_ENDS = ("/octa/round3", "/octa/eval", "/octa/data", "/harness/cache", "/harness/runs")
SKIP_FILES = ("rules_trial.log",)
SKIP_NAME_PARTS = ("report_printed", "torch_processes")

NUM = r"(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)"
SEP = r"(?:\s*(?:,\s*and|,\s*or|,|\bto\b|\band\b|\bor\b|\bthrough\b|-|–|\.\.\.?|/|;)\s*)"
WORD = (r"(?i)(?<![A-Za-z_])(--seeds?|--eyes?|--av-seeds|--panel-seed|--seed|random_seed|default_rng|SeedSequence|"
        r"noise seeds?|scan seeds?|tube fields?|seeds?|eyes?|SEEDS?|EYES?)(?![A-Za-z])")
TAIL = re.compile(r"^[\s=:(\[\"'`*]*(?:(?:of|numbers?|from|no\.?|number)\s+)?(?:tuple\(|list\(|sorted\()?(?:range\()?\s*"
                  r"(" + NUM + r"(?:" + SEP + NUM + r")*)")
GLUED = re.compile(r"(?i)(?<![A-Za-z])(eye|eyes|seed|seeds|nodes_seed|vessel_network_seed|model_spec_seed)_?(\d{1,12})(?![\d.])")
E_NAME = re.compile(r"(?<![A-Za-z0-9])e(\d{4,6})_[af]")
word_re = re.compile(WORD)
num_re = re.compile(NUM)


def closed(path: str) -> bool:
    return any(path.endswith(end) or (end + "/") in path for end in CLOSED_ENDS)


def files(root: str):
    if os.path.isfile(root):
        yield root
        return
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not closed(os.path.join(folder, d)))
        for name in sorted(names):
            if name in SKIP_FILES or any(part in name for part in SKIP_NAME_PARTS):
                continue
            if name.endswith(TYPES):
                yield os.path.join(folder, name)


hits: list[list] = []
scanned = 0
for root in ROOTS:
    for path in files(root):
        try:
            if os.path.getsize(path) > 5_000_000:
                continue
            with open(path, encoding="utf-8", errors="replace") as handle:
                rows = handle.read().split("\n")
        except OSError:
            continue
        scanned += 1
        for number, row in enumerate(rows, 1):
            if len(row) > 3000000:
                row = row[:3000000]
            low = row.lower()
            if "seed" not in low and "eye" not in low and "default_rng" not in low and "tube field" not in low \
                    and not E_NAME.search(row):
                continue
            for found in word_re.finditer(row):
                tail = TAIL.match(row[found.end(): found.end() + 160])
                if not tail:
                    continue
                for text in num_re.findall(tail.group(1)):
                    hits.append([int(text.replace(",", "")), found.group(1).lower(), path, number])
            for found in GLUED.finditer(row):
                hits.append([int(found.group(2)), found.group(1).lower() + "_glued", path, number])
            for found in E_NAME.finditer(row):
                hits.append([int(found.group(1)), "e_name", path, number])
json.dump(hits, open(OUT + "hunt_a_long_hits.json", "w"))
print("files scanned", scanned, "hits", len(hits))
