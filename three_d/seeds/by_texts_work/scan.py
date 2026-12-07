"""Map of the sentences that name a seed or an eye, by file. Reads only; opens no picture or array.

Usage: python -I -B scan.py [--ext .md,.txt] [--depth N] [--lines] ROOT [ROOT ...]

For every text file under the roots it prints the distinct numbers that stand beside the words
seed, eye, field, scan or a seed option, each with the first line that has it. With --lines it
prints every such line (cut to 300 characters) in the place of the summary.
Closed folders are pruned before they are listed.
"""

import os
import re
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
CLOSED_PATHS = {
    S + "/octa/round3",
    S + "/octa/eval",
    S + "/octa/data",
    S + "/three_d/exp1_kept",
    S + "/three_d/depth_forms",
    S + "/three_d/exp1/harness/cache",
    S + "/three_d/exp1/harness/cache_few",
    S + "/three_d/exp1/harness/runs_trial",
    S + "/three_d/exp1/harness/kept_for_the_record",
}
CLOSED_NAMES = {"answers_own", "test_answers_own"}
SKIP_NAMES = {"venv", "venvs", "node_modules", ".git", "tmp", "site-packages", "__pycache__"}
CLOSED_FILES = {"rules_trial.log"}
MOST_BYTES = 5_000_000

NUMBER = r"\d{1,9}"
LIST = rf"{NUMBER}(?:\s*(?:,|and|to|-|\.\.|through|/)\s*{NUMBER})*"
PATTERNS = [
    re.compile(rf"\b(seeds?|eyes?|tube fields?|scan seeds?)\s+(?:of\s+|=\s*|:\s*)?({LIST})", re.I),
    re.compile(rf"\b(eye|field|seed|e)_?(\d{{3,7}})\b", re.I),
    re.compile(rf"(--seeds?|--eyes?|--av-seeds|random_seed:?)\s*=?\s*({LIST})", re.I),
    re.compile(rf"\b(SEEDS?|EYES?)\s*=\s*[\[\(]?\s*(range\([^)]*\)|{LIST})"),
    re.compile(rf"\b(default_rng|RandomState|manual_seed|random\.seed|SeedSequence)\(\s*\[?\s*({LIST})"),
]


def wanted(root: str, extensions: tuple[str, ...], depth: int | None) -> list[str]:
    found = []
    base = root.rstrip("/").count("/")
    for folder, names, files in os.walk(root):
        names[:] = sorted(
            name
            for name in names
            if name not in SKIP_NAMES
            and name not in CLOSED_NAMES
            and os.path.join(folder, name) not in CLOSED_PATHS
        )
        if depth is not None and folder.count("/") - base >= depth:
            names[:] = []
        for name in sorted(files):
            if name in CLOSED_FILES or not name.endswith(extensions):
                continue
            path = os.path.join(folder, name)
            try:
                if os.path.getsize(path) <= MOST_BYTES:
                    found.append(path)
            except OSError:
                pass
    return found


def main() -> None:
    args = sys.argv[1:]
    extensions: tuple[str, ...] = (".md", ".txt", ".rst")
    depth = None
    lines = False
    roots = []
    while args:
        arg = args.pop(0)
        if arg == "--ext":
            extensions = tuple(args.pop(0).split(","))
        elif arg == "--depth":
            depth = int(args.pop(0))
        elif arg == "--lines":
            lines = True
        else:
            roots.append(arg)
    for root in roots:
        for part in CLOSED_PATHS:
            if root == part or root.startswith(part + "/"):
                raise SystemExit(f"closed: {root}")
        paths = [root] if os.path.isfile(root) else wanted(root, extensions, depth)
        for path in paths:
            try:
                with open(path, encoding="utf-8", errors="replace") as handle:
                    text = handle.read().split("\n")
            except OSError:
                continue
            first: dict[str, int] = {}
            shown = []
            for number, line in enumerate(text, 1):
                hit = False
                for pattern in PATTERNS:
                    for match in pattern.finditer(line):
                        token = f"{match.group(1).lower()} {match.group(2)}"
                        token = " ".join(token.split())
                        first.setdefault(token, number)
                        hit = True
                if hit and lines:
                    shown.append(f"  {number}: {line.strip()[:300]}")
            if not first:
                continue
            print(f"== {path.replace(S, '$S')} ({len(text)} lines)")
            if lines:
                print("\n".join(shown))
            else:
                print("   " + "; ".join(f"{token} @{number}" for token, number in first.items())[:1800])


if __name__ == "__main__":
    main()
