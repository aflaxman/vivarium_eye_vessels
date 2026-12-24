"""set_numbers.py NAME=VALUE [NAME=V1,V2 ...] [--write]: other defaults for numbers of a field with side trees, in every
place of the tree where code, a test or a document has them a second time.

    run.sh wt set_numbers.py --check                                          every name and every place, nothing written
    run.sh wt set_numbers.py crown_long=0.25 line_between=0.025,0.13          what would change
    run.sh wt set_numbers.py --file numbers.json --write                      a file {"name": value, ...} of a search
    then: black on the four files that it names, set_numbers.py --check, measure_pins.py field --write,
          numbers_of_documents.py --write, and the tests

NAME is a parameter of the beds (side_tree_*, line_*, middle_*, deep_line_*, deep_edge_*, deep_patch_*, crown_*) or one of
layers.SIDE_TREE_LAYERS. Written are: bed_params.PARAMS; the default of the number in side_trees.Rule, lines.Rule or
crowns.Rule; layers.SIDE_TREE_LAYERS; the table of tests/test_retina_bed_params.py; THE_LAYERS of
tests/test_retina_capillaries_side_trees.py; and the row of docs/model.md, 12.5, where there is one. The comments beside the
numbers in bed_params.py are not touched: every line that names a number is printed, to be looked at by hand. The pins of the
forest, of the crowns and of the lines are of numbers of their own, so a default does not move them; that of the small field
does. Whether a field can be built with the new numbers is asked at the end (capillaries.check_parameters), before anything
is written."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from vivarium_eye_vessels.retina import bed_params, capillaries, crowns, layers, lines, side_trees

ROOT = Path(bed_params.__file__).resolve().parents[3]
FILES = {
    "params": Path(bed_params.__file__),
    "side_tree_": Path(side_trees.__file__),
    "line_": Path(lines.__file__),
    "crown_": Path(crowns.__file__),
    "layers": Path(layers.__file__),
    "table": ROOT / "tests/test_retina_bed_params.py",
    "field": ROOT / "tests/test_retina_capillaries_side_trees.py",
    "model": ROOT / "docs/model.md",
}
RULES = {"side_tree_": side_trees.Rule, "line_": lines.Rule, "crown_": crowns.Rule}
OF_THE_BEDS = ("side_tree_", "line_", "middle_", "deep_line_", "deep_edge_", "deep_patch_", "crown_")
NUMBER = r"-?\d+(?:\.\d+)?"
text = {name: path.read_text(encoding="utf-8") for name, path in FILES.items()}


def put(file, pattern, value, must=True):
    """Set what the group named ``it`` of the one place that a pattern finds holds; of a rule the place in its record."""
    begin, end = 0, len(text[file])
    if file in RULES:
        begin = text[file].index("\nclass Rule")
        end = text[file].index("\n\n\n", begin)
    found = list(re.compile(pattern, re.MULTILINE).finditer(text[file], begin, end))
    if len(found) != 1:
        if must or len(found) > 1:
            raise SystemExit(f"{FILES[file].name}: {len(found)} places and not one for {pattern}")
        return False
    one = found[0]
    text[file] = text[file][: one.start("it")] + value + text[file][one.end("it") :]
    return True


def in_the_document(name, new):
    """The default of a number in its row of the table of docs/model.md, 12.5, as the test of that table reads it."""
    whole = text["model"]
    begin = whole.index("### 12.5 The parameters of the beds")
    end = whole.index("### 12.6", begin)
    rows = [m for m in re.finditer(r"^\|([^|\n]*)\|([^|\n]*)\|[^\n]*\|$", whole[begin:end], re.M) if name in re.findall(r"`(\w+)`", m.group(1))]
    if not rows:
        return False
    (row,) = rows
    names, cell = re.findall(r"`(\w+)`", row.group(1)), row.group(2)
    parts = [m.span() for m in re.finditer(r"[^;]+", cell)]
    if len(parts) != len(names):
        parts = [m.span() for m in re.finditer(r"[^;,]+", cell)]
    assert len(parts) == len(names), (names, cell)
    a, b = parts[names.index(name)]
    part = cell[a:b]
    listed = re.match(r"\s*\(([^()]*)\)", part)
    said = [m.span() for m in re.finditer(NUMBER, part[: listed.end()] if listed else part)][: len(new)]
    assert len(said) == len(new), (name, part)
    for (one, other), number in reversed(list(zip(said, new))):
        part = part[:one] + plain(number) + part[other:]
    at = begin + row.start(2)
    text["model"] = whole[: at + a] + part + whole[at + b :]
    return True


def plain(number):
    """A number as a document writes it: 0.27, 2, 13."""
    return repr(int(number)) if float(number).is_integer() else repr(float(number))


def in_short(whole):
    """A text with every number written without the zeros at its end."""
    return re.sub(r"(\d)\.(?=\D)", r"\1", re.sub(r"(\.\d*?)0+(?=\D)", r"\1", whole))


def set_one(name, new):
    """One number in all its places; what of them there are."""
    many = new if isinstance(new, tuple) else (new,)
    if name in layers.SIDE_TREE_LAYERS:
        put("layers", rf'^    "{name}": (?P<it>.*),$', repr(new))
        put("field", rf'^    "{name}": (?P<it>.*),$', repr(new))
        # the paragraph of docs/model.md, 12.2, that gives them
        said = f"({', '.join(map(plain, new))})" if isinstance(new, tuple) else plain(new)
        begin = text["model"].index("**The layers of a field with side trees.**")
        found = list(re.compile(rf"`{name}`\s+(?P<it>\([^)]*\)|{NUMBER})").finditer(text["model"], begin, text["model"].index("\n\n", begin)))
        assert len(found) == 1, name
        text["model"] = text["model"][: found[0].start("it")] + said + text["model"][found[0].end("it") :]
        return ["layers", "field", "model"]
    places = ["params", "table"]
    put("params", rf"^    {name}=(?P<it>\([^)]*\)|[^,\n]+),", repr(new))
    put("table", rf"^    {name} (?P<it>[-\d][^\n]*)$", " ".join(repr(one) for one in many))
    for prefix, rule in RULES.items():
        field = name[len(prefix) :]
        if name.startswith(prefix) and field in rule.__dataclass_fields__:
            put(prefix, rf"^    {field}: [\w\[\], ]+ = (?:\(\n +(?=[\d-]))?(?P<it>\([^)]*\)|[^\s#]+)", repr(new))
            places.append(prefix)
    if in_the_document(name, many):
        places.append("model")
    return places


def as_the_default(name, said):
    """A value of the kind of the default: a whole number, a number, or as many as the default has."""
    old = layers.SIDE_TREE_LAYERS[name] if name in layers.SIDE_TREE_LAYERS else bed_params.PARAMS[name]
    parts = said.split(",") if isinstance(said, str) else list(said) if isinstance(said, (list, tuple)) else [said]
    was = old if isinstance(old, tuple) else (old,)
    if len(parts) != len(was):
        raise SystemExit(f"{name} has {len(was)} numbers and not {len(parts)}")
    new = tuple(type(one)(round(float(part)) if isinstance(one, int) else float(part)) for one, part in zip(was, parts))
    return old, new if isinstance(old, tuple) else new[0]


names = [n for n in bed_params.PARAMS if n.startswith(OF_THE_BEDS)] + list(layers.SIDE_TREE_LAYERS)
if "--check" in sys.argv:
    before = dict(text)
    for name in names:
        old = layers.SIDE_TREE_LAYERS[name] if name in layers.SIDE_TREE_LAYERS else bed_params.PARAMS[name]
        set_one(name, old)
        for file in text:
            if text[file] != before[file] and in_short(text[file]) == in_short(before[file]):  # 0.80 for 0.8, 1.0 for 1
                text[file] = before[file]
            if text[file] != before[file]:
                a, b = before[file].splitlines(), text[file].splitlines()
                other = [(x, y) for x, y in zip(a, b) if x != y]
                print(f"{FILES[file].name}: {name}: {other[0][0].strip()[:90]!r} is written {other[0][1].strip()[:90]!r}")
                text[file] = before[file]
    print(f"{len(names)} names, each found in every place")
    raise SystemExit
given = {}
if "--file" in sys.argv:
    given.update(json.loads(Path(sys.argv[sys.argv.index("--file") + 1]).read_text(encoding="utf-8")))
given.update(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
unknown = [n for n in given if n not in names]
if unknown:
    raise SystemExit(f"no numbers of a field with side trees: {unknown}")
changed = {}
for name, said in given.items():
    old, new = as_the_default(name, said)
    if new == old:
        continue
    print(f"{name}: {old} -> {new}   ({', '.join(FILES[p].name for p in set_one(name, new))})")
    changed[name] = new
print("lines that name them and are not written:")
for path in [*sorted((ROOT / "src/vivarium_eye_vessels/retina").glob("*.py")), *sorted((ROOT / "tests").glob("test_retina_*.py")), ROOT / "docs/model.md", ROOT / "docs/validation.md", ROOT / "README.rst", ROOT / "CHANGELOG.rst"]:
    if path == FILES["table"]:
        continue
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        for name in changed:
            if re.search(rf"\b{name}\b", line) and not re.match(rf"^    {name}=|^\| ", line):
                print(f"   {path.name}:{number}: {line.strip()[:150]}")
of_beds = {n: v for n, v in changed.items() if n not in layers.SIDE_TREE_LAYERS}
capillaries.check_parameters({"side_trees": 1, **of_beds})
print("a field with these numbers is not refused")
if "--write" in sys.argv:
    for name, path in FILES.items():
        part = path.with_suffix(".part_of_d")
        part.write_text(text[name], encoding="utf-8")
        os.replace(part, path)
    print("written")
