"""Scans a folder for numbers that are used as seeds: in scripts, in small records and in names.

    scan.py ROOT [--names] [--texts] [--scripts] [--show N] [--min-count K] [--only REGEX]

It reads text files only (never a picture or an array), skips links, files above 5 MB and
the folders that are closed to this reader, and prints every distinct find with its count
and the first places.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
CLOSED = [
    S + "/octa/round3",
    S + "/octa/eval",
    S + "/octa/data",
    S + "/three_d/exp1_kept",
    S + "/three_d/depth_forms",
    S + "/three_d/exp1/harness/cache",
    S + "/three_d/exp1/harness/cache_few",
    S + "/three_d/exp1/harness/runs_trial",
    S + "/three_d/exp1/harness/kept_for_the_record",
    S + "/three_d/exp1/harness/rules_trial.log",
    S + "/three_d/seeds/by_texts.json",
]
CLOSED_NAMES = {"answers_own", "test_answers_own"}
SKIP_NAMES = {"venv", "venvs", "node_modules", ".git", "tmp", "site-packages", "__pycache__"}
SCRIPTS = {".py", ".sh", ".js"}
TEXTS = {".md", ".json", ".txt", ".yaml", ".yml", ".rst", ".html", ".log", ".csv", ".jsonl"}
MAX_BYTES = 5_000_000

NUM = r"[0-9][0-9_]*"
LIST = r"[\[\(]?\s*" + NUM + r"(?:\s*(?:,|to|and|-|\.\.|\+)\s*" + NUM + r")*\s*[\]\)]?"
PATTERNS = [
    ("assign", re.compile(r"\b(\w*(?:seed|eye)s?\w*)\s*[=:]\s*(\*?\s*(?:tuple\(|list\()?(?:range\(\s*" + NUM + r"(?:\s*,\s*" + NUM + r")*\s*\)|" + LIST + r"))", re.I)),
    ("option", re.compile(r"(--(?:av-)?(?:seeds?|eyes?|panel-seed|fields?)\b)[ =\"',]+(" + NUM + r"(?:[,\-]" + NUM + r")*)", re.I)),
    ("prose", re.compile(r"\b((?:seed|eye|tube field)s?)\s+(" + NUM + r"(?:\s*(?:,|to|and|-)\s*" + NUM + r")*)", re.I)),
    ("name", re.compile(r"\b((?:eye|seed|field)_?)([0-9]{2,})\b", re.I)),
    ("name", re.compile(r"\b(e)([0-9]{3,})_f", re.I)),
    ("call", re.compile(r"\b((?:generate|run|init_state|eye_anatomy|grow_eye|grow|grown|build_eye|make_eye|cached_eye|of_seed|make_field|acquire|draw)\()\s*(?:\w+\s*,\s*)?(" + NUM + r")\s*[,\)]")),
    ("range", re.compile(r"\b(range\()\s*(" + NUM + r"\s*,\s*" + NUM + r")\s*\)")),
    ("rng", re.compile(r"\b((?:default_rng|manual_seed|random\.seed|RandomState|SeedSequence|np\.random\.seed|torch\.manual_seed)\()\s*\[?\s*(" + NUM + r"(?:\s*,\s*" + NUM + r")*)")),
]
NAME_PATTERNS = [
    re.compile(r"(?<![a-z])(eye|seed|field)_?([0-9]{1,})(?![0-9])", re.I),
    re.compile(r"(?<![a-z0-9])(e)([0-9]{3,})_f", re.I),
    re.compile(r"(?<![a-z0-9])(s)([0-9]{1,2})(?![0-9a-z])", re.I),
    re.compile(r"(?<![0-9])([0-9]{4,})(?=_(?:fovea|disc|3mm|6mm|temporal))", re.I),
]


def closed(path: str) -> bool:
    return any(path == one or path.startswith(one + "/") for one in CLOSED)


def walk(root: str):
    for folder, folders, files in os.walk(root, followlinks=False):
        folders[:] = sorted(
            name
            for name in folders
            if name not in SKIP_NAMES
            and name not in CLOSED_NAMES
            and not closed(os.path.join(folder, name))
            and not os.path.islink(os.path.join(folder, name))
        )
        yield folder, folders, sorted(files)


def ranges(numbers: set[int]) -> str:
    out, run = [], []
    for number in sorted(numbers):
        if run and number == run[-1] + 1:
            run.append(number)
        else:
            if run:
                out.append(run)
            run = [number]
    if run:
        out.append(run)
    return ", ".join(str(r[0]) if len(r) == 1 else f"{r[0]}-{r[-1]}" for r in out)


def names(root: str, show: int) -> None:
    found: dict[tuple[str, str], set[int]] = defaultdict(set)
    example: dict[tuple[str, str], str] = {}
    for folder, folders, files in walk(root):
        for name in [*folders, *files]:
            if closed(os.path.join(folder, name)):
                continue
            for pattern in NAME_PATTERNS:
                for match in pattern.finditer(name):
                    groups = match.groups()
                    word, number = (groups[0].lower(), groups[1]) if len(groups) == 2 else ("n", groups[0])
                    shape = pattern.sub(lambda m: (m.group(1) if len(m.groups()) == 2 else "") + "#", name)
                    shape = re.sub(r"[0-9]+", "#", shape)
                    key = (os.path.relpath(folder, root), word + ":" + shape)
                    found[key].add(int(number))
                    example.setdefault(key, os.path.join(folder, name))
    by_folder: dict[tuple[str, str], set[int]] = defaultdict(set)
    first: dict[tuple[str, str], str] = {}
    for (folder, shape), numbers in found.items():
        word = shape.split(":")[0]
        by_folder[(folder, word)] |= numbers
        first.setdefault((folder, word), example[(folder, shape)])
    for (folder, word), numbers in sorted(by_folder.items()):
        print(f"{folder}  [{word}]  {ranges(numbers)}   e.g. {first[(folder, word)]}")


def contents(root: str, kinds: set[str], show: int, least: int, only: str | None) -> None:
    found: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    count: dict[tuple[str, str, str], int] = defaultdict(int)
    wanted = re.compile(only, re.I) if only else None
    for folder, _, files in walk(root):
        for name in files:
            path = os.path.join(folder, name)
            if os.path.splitext(name)[1].lower() not in kinds or closed(path) or os.path.islink(path):
                continue
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    continue
                with open(path, encoding="utf-8", errors="replace") as lines:
                    for number, line in enumerate(lines, start=1):
                        if len(line) > 4000:
                            line = line[:4000]
                        low = line.lower()
                        if "seed" not in low and "eye" not in low and "range(" not in low and "field" not in low and "_rng" not in low:
                            continue
                        for kind, pattern in PATTERNS:
                            for match in pattern.finditer(line):
                                key = (kind, match.group(1).lower(), " ".join(match.group(2).split()))
                                if wanted and not wanted.search(" ".join(key)):
                                    continue
                                count[key] += 1
                                if len(found[key]) < show:
                                    found[key].append(f"{os.path.relpath(path, root)}:{number}")
            except OSError:
                continue
    for key in sorted(count, key=lambda k: (k[0], k[1], k[2])):
        if count[key] >= least:
            print(f"{key[0]:6s} {key[1]} {key[2]}  x{count[key]}  {'; '.join(found[key])}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    parser.add_argument("--names", action="store_true")
    parser.add_argument("--texts", action="store_true")
    parser.add_argument("--scripts", action="store_true")
    parser.add_argument("--show", type=int, default=2)
    parser.add_argument("--min-count", type=int, default=1)
    parser.add_argument("--only", default=None)
    args = parser.parse_args()
    root = os.path.abspath(args.root)
    if closed(root):
        print("closed:", root)
        return 2
    if args.names:
        names(root, args.show)
    kinds = (SCRIPTS if args.scripts else set()) | (TEXTS if args.texts else set())
    if kinds:
        contents(root, kinds, args.show, args.min_count, args.only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
