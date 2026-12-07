"""Find files that write out a number of one of the three presets that carry a notice of their own. Reads only.

Usage: notice_numbers.py TREE_DIR PATHS_FILE MODULE_PY OUT_PREFIX
PATHS_FILE: one path per line, relative to TREE_DIR ('-' for every file of the tree). MODULE_PY: the module of the
package that holds the three presets number by number (octa/presets_noncommercial.py of the development branch); the
numbers are read from it when the script runs, and this script holds none of them.

Three readings of every line of a file, each counted by file:
  strong   the line names one of the three presets (by its name, or a Triton or an AngioVue of 3 mm in words) and
           holds a number that this preset has at a place other than its scan pattern, and that is no nought, no one
           and no whole number below ten;
  field    the line holds the name of a field of a preset (a name with an underscore or of nine letters or more)
           and a number that one of the three presets has in that field, in a file that names one of the three
           presets (in its text or in its own name);
  sets     the line names one of the two data sets behind the notice (the names are read from the module's evidence)
           and holds a number with a decimal point.
Writes OUT_PREFIX.by_file.tsv (file, strong, field, sets) and OUT_PREFIX.places.txt (the lines found: they hold
numbers under the notice, so this file is not published).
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


def numbers_of(value: object) -> list[float]:
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, (tuple, list)):
        return [x for item in value for x in numbers_of(item)]
    if isinstance(value, dict):
        return [x for item in value.values() for x in numbers_of(item)]
    return []


def telling(x: float) -> bool:
    return x not in (0.0, 1.0) and not (x == int(x) and abs(x) < 10)


by_preset: dict[str, set[float]] = {}
by_field: dict[str, set[float]] = {}
for name in module.NAMES:
    for place, value in module.VALUES[name].items():
        field = place.split(".")[-1]
        if place.split(".")[0] in SCAN_PATTERN:
            continue
        for x in numbers_of(value):
            if telling(x):
                by_preset.setdefault(name, set()).add(x)
            if x not in (0.0, 1.0) and ("_" in field or len(field) >= 9):  # a field with a name of its own
                by_field.setdefault(field, set()).add(x)
for field, value in getattr(module, "RANDOMISER", {}).items():
    for y in numbers_of(value):
        by_field.setdefault(field, set()).add(y)
        for name in module.NAMES:
            by_preset.setdefault(name, set()).add(y)
evidence = " ".join(str(text) for name in module.NAMES for text in module.EVIDENCE[name].values())
sets = sorted({word for word in re.findall(r"\b[A-Z][A-Z-]{4,}\b", evidence) if word in ("OCTAGON", "UT-FSOCTA")})
assert len(sets) == 2, sets
SETS = re.compile("|".join(re.escape(word).replace(r"\-", "-?") for word in sets) + "|FSOCTA", re.I)
NAMED = {
    "angiovue_3mm": re.compile(r"angiovue_3mm|angiovue,?[ -]?3[ -]?mm|3[ -]?mm angiovue", re.I),
    "triton_3mm": re.compile(r"triton_3mm|\btriton\b", re.I),
    "triton_6mm": re.compile(r"triton_6mm|\btriton\b", re.I),
}
ANY_NAMED = re.compile(r"angiovue_3mm|triton_3mm|triton_6mm|\btriton\b|angiovue,?[ -]?3[ -]?mm", re.I)
NUMBER = re.compile(r"(?<![A-Za-z0-9_.])[+-]?(\d+\.\d+|\.\d+|\d+)(?:[eE][+-]?\d+)?(?![A-Za-z0-9_]|\.\d)")
FIELD = re.compile(r"\b(" + "|".join(sorted((re.escape(f) for f in by_field), key=len, reverse=True)) + r")\b")


def close(a: float, b: float) -> bool:
    return abs(a - b) <= 1e-9 * max(1.0, abs(b))


def values_in(line: str) -> list[tuple[float, bool]]:
    found = []
    for match in NUMBER.finditer(line):
        try:
            x = float(match.group(0))
        except ValueError:
            continue
        found.append((x, "." in match.group(0)))
        if re.match(r"\s*%", line[match.end():]):
            found.append((x / 100.0, True))
    return found


if paths_file == "-":
    paths = sorted(p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file())
else:
    paths = [line.strip() for line in Path(paths_file).read_text().splitlines() if line.strip()]
rows: list[str] = []
places: list[str] = []
totals = [0, 0, 0]
for rel in paths:
    path = tree / rel
    try:
        text = path.read_bytes().decode("utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    names_a_preset = bool(ANY_NAMED.search(text) or ANY_NAMED.search(rel))
    strong = field_hits = set_hits = 0
    for number, line in enumerate(text.split("\n"), start=1):
        if len(line) > 4000:
            line = line[:4000]
        found = None
        for name, pattern in NAMED.items():
            if pattern.search(line):
                found = found if found is not None else values_in(line)
                if any(close(x, y) for x, _ in found for y in by_preset.get(name, ())):
                    strong += 1
                    places.append(f"[strong] {rel}:{number}: {line.strip()[:300]}")
                    break
        if names_a_preset:
            fields = FIELD.findall(line)
            if fields:
                found = found if found is not None else values_in(line)
                if any(close(x, y) for x, _ in found for f in fields for y in by_field[f]):
                    field_hits += 1
                    places.append(f"[field] {rel}:{number}: {line.strip()[:300]}")
        if SETS.search(line):
            found = found if found is not None else values_in(line)
            if any(decimal for _, decimal in found):
                set_hits += 1
                places.append(f"[sets] {rel}:{number}: {line.strip()[:300]}")
    if strong or field_hits or set_hits:
        rows.append(f"{rel}\t{strong}\t{field_hits}\t{set_hits}")
        totals = [totals[0] + bool(strong), totals[1] + bool(field_hits), totals[2] + bool(set_hits)]
Path(prefix + ".by_file.tsv").write_text("file\tstrong\tfield\tsets\n" + "".join(row + "\n" for row in rows))
Path(prefix + ".places.txt").write_text("".join(line + "\n" for line in places))
print(f"{len(paths)} files read; files with a strong line {totals[0]}, with a field line {totals[1]}, "
      f"with a line of the two sets {totals[2]}; {len(rows)} files in all")
