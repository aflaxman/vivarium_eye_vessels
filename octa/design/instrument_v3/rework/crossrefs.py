"""Mechanical checks of the specification after the rework: tests named and defined, sections cited
and present, risks, requirements, decisions and questions in range, the cells of every table row.

Usage: python -I crossrefs.py SPEC
"""
import re
import sys
from collections import Counter

path = sys.argv[1]
lines = open(path, encoding="utf-8").read().split("\n")
text = "\n".join(lines)

# sections that exist
sections = set()
for n, line in enumerate(lines, 1):
    m = re.match(r"^(#{2,3}) (\d+(?:\.\d+)?)\.? ", line)
    if m:
        sections.add(m.group(2))
print("sections:", len(sections), sorted(sections, key=lambda s: [int(p) for p in s.split(".")]))

# tests defined (a list item that starts with the id) and tests named
defined = Counter()
for line in lines:
    m = re.match(r"^- (T-[A-Z]+\d+)\b", line)
    if m:
        defined[m.group(1)] += 1
named = Counter(re.findall(r"\bT-[A-Z]+\d+\b", text))
print("tests defined:", len(defined), "named:", len(named))
print("defined twice:", [t for t, c in defined.items() if c > 1])
print("named and not defined:", sorted(set(named) - set(defined)))
print("defined and named nowhere else:", sorted(t for t in defined if named[t] == 1))

# section numbers cited that do not exist: N.M with N from 1 to 12, in a citing context
cited = Counter()
for n, line in enumerate(lines, 1):
    for m in re.finditer(r"(?<![\d.,])\b(1[0-2]|[1-9])\.(\d{1,2})\b(?![\d.]*\s*(?:um|mm|px|ms|SD|%|times|GB|MB|s\b|to\b|x\b))", line):
        token = m.group(0)
        before = line[max(0, m.start() - 24) : m.start()]
        if re.search(r"(\(|section |sections |of |in |and |, |; |see |by |: )$", before) and token not in sections:
            cited[token] += 1
            if cited[token] <= 2:
                print(f"  cited, no such section? {token} line {n}: ...{line[max(0, m.start() - 50): m.end() + 30]}")

# ranges
for name, pattern, top in (
    ("risk", r"\bR(\d+)\b", 29),
    ("requirement", r"\bQ(\d+)\b", 30),
    ("decision", r"\bD(\d+)\b", 25),
    ("question", r"\bquestions? (\d+)\b", 18),
):
    found = Counter(int(v) for v in re.findall(pattern, text))
    over = sorted(v for v in found if v > top or v < 1)
    print(name, "max named", max(found) if found else None, "out of range:", over)

# cells of the rows of a table
start = None
header = 0
for n, line in enumerate(lines, 1):
    if line.startswith("|"):
        cells = len(re.findall(r"(?<!\\)\|", line)) - 1
        if start is None:
            start, header = n, cells
        elif cells != header:
            print(f"  table from line {start}: row at line {n} has {cells} cells, header {header}")
    else:
        start = None

# leftovers of the text before the reviews
for word in (
    "ten scans", "fourteen eyes", "three conditions", "package 11 ", "package 11,", "package 11.",
    "package 11)", "packages 9 and 11 ", "four tests", "kept for each pair", "capillaries.eye_plan",
    "196 trainings", "fifteen new tests", "min(1,", "seven of the", "seven scans",
):
    hits = [n for n, line in enumerate(lines, 1) if word in line]
    if hits:
        print(f"  leftover {word!r}: lines {hits}")

# gendered pronouns
for n, line in enumerate(lines, 1):
    if re.search(r"\b(he|she|his|her|him|hers)\b", line):
        print(f"  pronoun line {n}: {line[:120]}")
