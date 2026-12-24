"""Set the numbers of plex_3mm_matched anew, wherever they stand:

    /opt/vev/bin/python -B set_anew.py SETTINGS.json [--write] [--tree TREE]

SETTINGS.json has the numbers by their places in a preset, as trial/settings.json has them: a number, a pair of numbers as a list, and the bound of a slab or
of a noise zone as ["IPL_INL", -5.0]. A place that the file does not name stays as it is. TREE is the work tree unless it is said otherwise.

The two bounds of the noise zones that follow from the two slabs (noise.0.bottom from slabs.superficial.bottom, noise.1.top from slabs.deep.top) go with
their slab where the file names the slab alone. What the noise grows by with the tissue may be 0 in the inner zone (noise.0.scale_per_um), and is above 0 in
the outer one (noise.1.scale_per_um): with 0 in the inner zone, or without, every sentence, entry of evidence and test holds.

What the deep slab loses to the removal of projections (removal_loss) is above 0 and no more than 1. Its entry of evidence gives what was read on the published
pairs, and what pictures of the model gave without a loss and with one of 0.5: that 0.5 is of the trial, stays what it is when the number is set anew, and
stands in the entry and in docs/model.md, 13.3. Whoever has the number of a search moves its entry (_OF_THE_LOSS in presets.py) to those of the search: see
REPORT_H.md.

Without --write the script says what would change and writes nothing. With it, it writes the four places that have a copy, or none of them: the table
_SET_ANEW of octa/presets.py, its second copy MATCHED in tests/test_octa_presets.py, the table of docs/model.md, 13.3, and the digest in
tests/test_octa_presets_noncommercial.py. Numbers are given to three digits, as those places have them; where that rounds a number, it is said.

Nothing else has a copy of a number. The spread of the black that the preset brings to the randomiser, its entry of evidence and what the tests ask of it
are computed from the whites. What was MEASURED with the numbers is another thing: the script ends with the list of those sentences and of the scripts
that measure them.

It stops, and writes nothing, where a sentence or a test would become untrue that no table holds: a place that the preset does not set anew; a value of
another kind; a noise zone that does not end, or begin, where its slab does; a surface other than the evidence names; a superficial slab that ends below its border or a deep
one that begins below the published place, of which the sentences say "above"; a number that the evidence says was held at 0; a form that would be off; a
white that is not far below that of plex_3mm; and a number that one of the three presets under a notice has at a field of that name, which by the rule of
the notice stands in no other file, as a test finds: there another last digit helps."""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/loss"
asked = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
asked.add_argument("settings", type=Path)
asked.add_argument("--write", action="store_true")
asked.add_argument("--tree", type=Path, default=Path(HERE))
asked = asked.parse_args()
PRESETS = asked.tree / "src/vivarium_eye_vessels/octa/presets.py"
TESTS = asked.tree / "tests/test_octa_presets.py"
DIGESTS = asked.tree / "tests/test_octa_presets_noncommercial.py"
MODEL = asked.tree / "docs/model.md"
# a bound of a noise zone, and the bound of the slab from which it follows
FOLLOWS = {"noise.0.bottom": "slabs.superficial.bottom", "noise.1.top": "slabs.deep.top"}
SURFACES = {"slabs.superficial.bottom": "IPL_INL", "slabs.deep.top": "ZEISS_IPL"}
HELD_AT_0 = ("display.row_offset_removal", "motion.drift_even")
# noise.0.scale_per_um is not among them: its zone has either rule, and nothing that is written says which but the number
ON = ("removal_loss", "display.background_most", "display.background_wide", "gaps.looks", "motion.drift_um", "noise.1.scale_per_um")
WHITE_OF_PLEX = 1.08
MEASURED = """What was MEASURED with the numbers of the preset, or on fields with side trees, stands in sentences and is not written by this script:
measure_all.sh (instrument_3/work) measures all of it once more and says before each number where it stands. In short: NOT_CLAIMED, _UNDER_THE_DRIFT and
_OF_THE_DRIFT in octa/presets.py; docs/model.md 13.7, 13.10 and 13.11; docs/validation.md 7.1; the docstring of line_wander; CHANGELOG.rst; README.rst.
Of a loss (removal_loss) hang the shares of black of the deep slab (13.7, m2_black.py) and the seconds of a scan (13.11, cost_of_a_scan.py).
True whatever the numbers are, because the sentences name those that they were computed with: steps_read.py (docs/model.md 13.5, motion.py)."""


def settled(place, value):
    """A value as the package holds it: numbers to three digits, a pair as a tuple."""
    if isinstance(value, (list, tuple)):
        return tuple(one if isinstance(one, str) else settled(place, one) for one in value)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        sys.exit(f"Nothing is written: {place} takes a number, a pair of numbers or a surface with an offset; got {value!r}")
    return float(f"{value:.3g}")


def kind_of(value):
    return tuple(type(one) for one in value) if isinstance(value, tuple) else type(value)


def in_code(value):
    if isinstance(value, tuple):
        return "(" + ", ".join(f'"{one}"' if isinstance(one, str) else repr(one) for one in value) + ")"
    return repr(value)


def in_the_document(value):
    if isinstance(value, tuple) and isinstance(value[0], str):
        surface, offset = value
        return f"{abs(offset):g} um {'above' if offset < 0 else 'below'} `{surface}`" if offset else f"`{surface}`"
    return ", ".join(f"{one:g}" for one in value) if isinstance(value, tuple) else f"{value:g}"


def table_of(text, begins):
    """The rows of a table in a source, by place, as values."""
    body = re.search(rf"^{begins} = \{{\n(.*?)^\}}\n", text, re.M | re.S).group(1)
    return ast.literal_eval("{" + body + "}")


def replaced(text, part, pattern, value):
    """A text with one row of one of its tables changed: ``part`` are the words with which the table begins and those that stand behind it."""
    first = text.index(part[0])
    last = text.index(part[1], first)
    row, count = re.subn(pattern, lambda found: found.group(1) + value + found.group(2), text[first:last], flags=re.M)
    if count != 1:
        sys.exit(f"Nothing is written: {pattern!r} stands {count} times in its table")
    return text[:first] + row + text[last:]


given = json.loads(asked.settings.read_text(encoding="utf-8"))
for zone, slab in FOLLOWS.items():
    if slab in given and zone not in given:
        given[zone] = given[slab]
        print(f"{zone} goes with {slab}: {given[slab]}")
now = table_of(PRESETS.read_text(encoding="utf-8"), r"_SET_ANEW: dict\[str, Any\]")
new, stop, rounded = dict(now), [], []
for place, value in given.items():
    if place not in now:
        stop.append(f"{place} is no number that plex_3mm_matched sets anew. A new one needs its entry of evidence, a row in _SET_ANEW, in MATCHED and in 13.3, and the counts there")
        continue
    made = settled(place, value)
    if kind_of(made) != kind_of(now[place]):
        stop.append(f"{place} takes a value of the kind of {now[place]!r}; got {value!r}")
        continue
    if made != (tuple(value) if isinstance(value, list) else value):
        rounded.append(f"{place}: {value} is written as {made}")
    new[place] = made
if not stop:
    for zone, slab in FOLLOWS.items():
        if new[zone] != new[slab]:
            stop.append(f"{zone} is {slab} by its entry of evidence, the documents and the tests; got {new[zone]} and {new[slab]}")
    for place, surface in SURFACES.items():
        if new[place][0] != surface:
            stop.append(f"{place} is counted from {surface} by its evidence, the documents and the tests; got {new[place]}")
        elif not new[place][1] < 0:
            stop.append(f"{place} lies above {surface} by every sentence that names it; got {new[place]}")
    for place in HELD_AT_0:
        if new[place] != 0.0:
            stop.append(f"{place} is 0 by its entry of evidence, which would be another; got {new[place]}")
    for place in ON:
        if (new[place][0] if isinstance(new[place], tuple) else new[place]) == 0.0:
            stop.append(f"{place} = 0 switches its form off: the entries of evidence, the counts, NOT_CLAIMED and the documents say that the preset has it on")
    if not new["display.white"] < 0.5 * WHITE_OF_PLEX:
        stop.append(f"display.white = {new['display.white']} is not far below that of plex_3mm ({WHITE_OF_PLEX}), as the sentences on the black say")
if stop:
    sys.exit("Nothing is written:\n  " + "\n  ".join(stop))

changed = {place: value for place, value in new.items() if value != now[place]}
for line in rounded:
    print("to three digits,", line)
print(f"{len(given)} numbers given, {len(changed)} change:" if changed else "Every number is what it was.")
for place, value in changed.items():
    print(f"  {place}: {in_code(now[place])} -> {in_code(value)}")
left = sorted(set(now) - set(given))
if left:
    print("not named by the file, and left as they are:", ", ".join(left))
if not asked.write or not changed:
    sys.exit()

texts = {path: path.read_text(encoding="utf-8") for path in (PRESETS, TESTS, MODEL, DIGESTS)}
before = dict(texts)
OF_THE_DOCUMENT = ("**A preset that was matched to published pictures.**", "**Three presets carry a notice")
for place, value in changed.items():
    row = rf'^(    "{re.escape(place)}": )[^\n]*?(,)$'
    texts[PRESETS] = replaced(texts[PRESETS], ("_SET_ANEW: dict", "\n}\n"), row, in_code(value))
    texts[TESTS] = replaced(texts[TESTS], ("MATCHED: Dict", "\n}\n"), row, in_code(value))
    texts[MODEL] = replaced(texts[MODEL], OF_THE_DOCUMENT, rf"^(\| `{re.escape(place)}` \| [^|\n]+ \| )[^|\n]+( \|)$", in_the_document(value))
PRESETS.write_text(texts[PRESETS], encoding="utf-8")
ask = "from vivarium_eye_vessels.octa import presets as p; m = p.PRESETS['plex_3mm_matched']; print(p.digest(m), p.RANDOMISER['plex_3mm_matched']['black_shift_sd'], p.plateau_gain(m))"
ran = subprocess.run([sys.executable, "-B", "-c", ask], capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(asked.tree / "src")})
if ran.returncode:
    PRESETS.write_text(before[PRESETS], encoding="utf-8")
    sys.exit("Nothing is written: the package refuses a number:\n" + ran.stderr.strip().splitlines()[-1])
digest, black, unit = ran.stdout.split()
# the rule of the notice, by the reading of its test: what it finds in the new texts that it does not find in those of before
ask = """import json, sys
import test_octa_presets_noncommercial as notice
before, now = json.load(sys.stdin)
known = {found.split(": ", 1)[1] for found in notice.numbers_out_of_place(before)}
print(json.dumps([found.split(": ", 1)[1].split(": ", 1)[1].strip() for found in notice.numbers_out_of_place(now) if found.split(": ", 1)[1] not in known]))
"""
both = [{str(path.relative_to(asked.tree)): some[path] for path in (PRESETS, TESTS, MODEL)} for some in (before, texts)]
paths = os.pathsep.join(str(asked.tree / part) for part in ("src", "tests"))
ran = subprocess.run([sys.executable, "-B", "-c", ask], input=json.dumps(both), capture_output=True, text=True, env={**os.environ, "PYTHONPATH": paths})
found = sorted(set(json.loads(ran.stdout))) if ran.returncode == 0 else ["the test of the notice could not be asked: " + ran.stderr.strip().splitlines()[-1]]
if found:
    PRESETS.write_text(before[PRESETS], encoding="utf-8")
    sys.exit("Nothing is written: a preset under a notice has the same number at a field of that name, and the tests of the notice would find it. Take another last digit:\n  " + "\n  ".join(found))
texts[DIGESTS] = replaced(texts[DIGESTS], ("DIGESTS = {", "\n}\n"), r'^(    "plex_3mm_matched": ")[0-9a-f]{64}(",)$', digest)
for path in (TESTS, MODEL, DIGESTS):
    path.write_text(texts[path], encoding="utf-8")
print(f"written to {asked.tree}: _SET_ANEW, MATCHED, the table of 13.3 and the digest {digest}")
print(f"computed from them: the spread of the black {black} V, the unit V {float(unit):.4g}")
print(MEASURED)
