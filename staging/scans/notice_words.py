"""A wider reading for numbers of the three presets under the notice, in prose. Reads only.

Usage: notice_words.py TREE_DIR PATHS_FILE MODULE_PY OUT_PREFIX
In a file that names one of the three presets (in its text or its own name), a line is found when it holds a
number with a decimal point that one of the presets which the file names has at a place other than its scan
pattern, together with a word of the field that holds it (speckle, smooth, tail, noise, scale, gain, white, ...:
the words are made from the names of the places). Writes OUT_PREFIX.by_file.tsv and OUT_PREFIX.places.txt (private:
the lines hold numbers under the notice).
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

tree, paths_file, module_py, prefix = sys.argv[1:5]
tree = Path(tree)
spec = importlib.util.spec_from_file_location("presets_under_the_notice", module_py)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
SCAN_PATTERN = {"a_scans", "b_scans", "field_mm", "export_pixels", "repeats", "volumes"}
STOP = {"um", "px", "ms", "per", "by", "of", "the", "v", "b", "sd", "min", "max", "0", "1", "ref"}


def numbers_of(value: object) -> list[float]:
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, (tuple, list)):
        return [x for item in value for x in numbers_of(item)]
    return []


pairs: dict[str, list[tuple[float, set[str]]]] = {}
for name in module.NAMES:
    for place, value in module.VALUES[name].items():
        if place.split(".")[0] in SCAN_PATTERN:
            continue
        words = {w for part in place.split(".") for w in part.split("_")} - STOP
        for x in numbers_of(value):
            if x != int(x):
                pairs.setdefault(name, []).append((x, words))
for field, value in module.RANDOMISER.items():
    for name in module.NAMES:
        pairs.setdefault(name, []).append((float(value), {"motion", "shape"}))
NAMED = {
    "angiovue_3mm": re.compile(r"angiovue_3mm|angiovue,?[ -]?3[ -]?mm|3[ -]?mm angiovue|\bangiovue\b", re.I),
    "triton_3mm": re.compile(r"triton_3mm|\btriton\b", re.I),
    "triton_6mm": re.compile(r"triton_6mm|\btriton\b", re.I),
}
NUMBER = re.compile(r"(?<![A-Za-z0-9_.])[+-]?(\d+\.\d+|\.\d+)(?:[eE][+-]?\d+)?(?![A-Za-z0-9_]|\.\d)")
if paths_file == "-":
    paths = sorted(p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file())
else:
    paths = [line.strip() for line in Path(paths_file).read_text().splitlines() if line.strip()]
rows, places = [], []
for rel in paths:
    try:
        text = (tree / rel).read_bytes().decode("utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    named = [name for name, pattern in NAMED.items() if pattern.search(text) or pattern.search(rel)]
    if not named:
        continue
    count = 0
    for number, line in enumerate(text.split("\n"), start=1):
        line = line[:4000]
        found = [float(m.group(0)) for m in NUMBER.finditer(line)]
        if not found:
            continue
        lowered = line.lower()
        hit = False
        for name in named:
            for x, words in pairs.get(name, []):
                if any(abs(x - y) <= 1e-9 for y in found) and any(re.search(r"\b" + re.escape(w), lowered) for w in words):
                    hit = True
                    break
            if hit:
                break
        if hit:
            count += 1
            places.append(f"{rel}:{number}: {line.strip()[:260]}")
    if count:
        rows.append(f"{rel}\t{count}")
Path(prefix + ".by_file.tsv").write_text("".join(row + "\n" for row in rows))
Path(prefix + ".places.txt").write_text("".join(line + "\n" for line in places))
print(f"{len(paths)} files read; {len(rows)} files with such a line, {len(places)} lines")
