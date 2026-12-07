"""Two narrower readings for numbers under the notice of three presets. Reads only.

Usage: notice_as_the_presets.py TREE_DIR PATHS_FILE MODULE_PY OUT_PREFIX
  of the sets   a line holds a number (with a decimal point) of a place whose evidence names one of the two data
                sets behind the notice, together with a word of the name of that place, in a file that names one
                of the three presets or one of the two sets;
  as its own    a line says 'preset' (or names one of the three presets) and holds a number with a decimal point
                that a preset which the file names has at a place other than its scan pattern, or the line is an
                assertion or an entry of a table of constants (a quoted name of a field, then the number).
Writes OUT_PREFIX.by_file.tsv (file, of the sets, as its own) and OUT_PREFIX.places.txt (private).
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
SETS = re.compile(r"OCTAGON|UT-?FSOCTA", re.I)


def numbers_of(value: object) -> list[float]:
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, (tuple, list)):
        return [x for item in value for x in numbers_of(item)]
    return []


of_sets: list[tuple[float, set[str]]] = []
own: dict[str, set[float]] = {}
fields: dict[str, set[float]] = {}
for name in module.NAMES:
    for place, value in module.VALUES[name].items():
        if place.split(".")[0] in SCAN_PATTERN:
            continue
        words = {w for part in place.split(".") for w in part.split("_")} - STOP
        for x in numbers_of(value):
            if x != int(x):
                own.setdefault(name, set()).add(x)
                if SETS.search(str(module.EVIDENCE[name].get(place, ""))):
                    of_sets.append((x, words))
            if x not in (0.0, 1.0):
                fields.setdefault(place.split(".")[-1], set()).add(x)
for field, value in module.RANDOMISER.items():
    of_sets.append((float(value), {"motion", "shape"}))
    for name in module.NAMES:
        own.setdefault(name, set()).add(float(value))
NAMED = {
    "angiovue_3mm": re.compile(r"angiovue_3mm|angiovue,?[ -]?3[ -]?mm|3[ -]?mm angiovue|\bangiovue\b", re.I),
    "triton_3mm": re.compile(r"triton_3mm|\btriton\b", re.I),
    "triton_6mm": re.compile(r"triton_6mm|\btriton\b", re.I),
}
PRESET_WORD = re.compile(r"\bpresets?\b|angiovue_3mm|triton_[36]mm|\btriton\b", re.I)
NUMBER = re.compile(r"(?<![A-Za-z0-9_.])[+-]?(\d+\.\d+|\.\d+)(?:[eE][+-]?\d+)?(?![A-Za-z0-9_]|\.\d)")
QUOTED_FIELD = re.compile(r"[\"'`](" + "|".join(sorted((re.escape(f) for f in fields), key=len, reverse=True))
                          + r")[\"'`]\]?\s*(?:[:=]=?|\()\s*([+-]?\d+(?:\.\d+)?)")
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
    if not named and not SETS.search(text):
        continue
    a = b = 0
    for number, line in enumerate(text.split("\n"), start=1):
        line = line[:4000]
        found = [float(m.group(0)) for m in NUMBER.finditer(line)]
        lowered = line.lower()
        if found and any(any(abs(x - y) <= 1e-9 for y in found) and any(re.search(r"\b" + re.escape(w), lowered)
                                                                       for w in words) for x, words in of_sets):
            a += 1
            places.append(f"[of the sets] {rel}:{number}: {line.strip()[:260]}")
        as_own = False
        if found and PRESET_WORD.search(line):
            as_own = any(abs(x - y) <= 1e-9 for name in named for x in own.get(name, ()) for y in found)
        for match in QUOTED_FIELD.finditer(line):
            if named and any(abs(float(match.group(2)) - x) <= 1e-9 for x in fields[match.group(1)]):
                as_own = True
        if as_own:
            b += 1
            places.append(f"[as its own] {rel}:{number}: {line.strip()[:260]}")
    if a or b:
        rows.append(f"{rel}\t{a}\t{b}")
Path(prefix + ".by_file.tsv").write_text("file\tof the sets\tas its own\n" + "".join(row + "\n" for row in rows))
Path(prefix + ".places.txt").write_text("".join(line + "\n" for line in places))
print(f"{len(paths)} files read; {len(rows)} files with such a line: "
      f"{sum(1 for r in rows if r.split(chr(9))[1] != '0')} of the sets, {sum(1 for r in rows if r.split(chr(9))[2] != '0')} as its own")
