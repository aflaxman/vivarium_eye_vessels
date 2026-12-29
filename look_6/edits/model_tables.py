"""The two tables of docs/model.md 13.3 that hold the matched preset beside plex_3mm and the preset of the exports beside the matched one, written from the presets and the lists of the tests."""
import re, sys
from pathlib import Path
M = Path("SCRATCH/mend")
sys.path[:0] = [str(M / "src"), str(M / "tests")]
import test_octa_presets as t
from vivarium_eye_vessels.octa.presets import PRESETS
path = M / "docs" / "model.md"
text = path.read_text(encoding="utf-8")
of_plex, of_matched, of_export = (t.numbers_of(PRESETS[n]) for n in ("plex_3mm", "plex_3mm_matched", "plex_3mm_export"))

def said(value):
    if isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], str):
        surface, offset = value
        return f"`{surface}`" if not offset else f"{abs(offset):g} um {'above' if offset < 0 else 'below'} `{surface}`"
    if isinstance(value, tuple):
        return ", ".join(f"{v:g}" for v in value)
    if isinstance(value, str):
        return f"`{value}`"
    return f"{value:g}"

a = text.index("**A preset that was matched to published pictures.**")
b = text.index("**A preset that was fitted on scans as the device exports them.**")
c = text.index("**Three presets carry a notice of their own.**")
row = re.compile(r"^\| `([\w.]+)` \| ([^|]+) \| ([^|]+) \|$", re.M)
# the matched beside plex_3mm: the order that stands, with the new places where they belong
old = {m.group(1): m.group(0) for m in row.finditer(text[a:b])}
order = [p for p in old if p in t.MATCHED]
def after(place, *new):
    k = order.index(place) + 1
    order[k:k] = [n for n in new if n not in order]
after("speckle_corr", "speckle_rule")
after("slabs.deep.top", "slabs.deep.gain")
after("removal_haze", "uneven.capillaries", "uneven.venules", "uneven.along_um", "uneven.patches", "veil.level", "veil.patches_um", "veil.begins", "veil.reach_um", "veil.lumen", "veil.grain")
assert sorted(order) == sorted(t.MATCHED), set(order) ^ set(t.MATCHED)
rows = []
for p in order:
    was = "off" if t.is_on(p, t.MATCHED) else said(of_plex[p])
    now = said(t.MATCHED[p])
    line = f"| `{p}` | {was} | {now} |"
    if p in old and t.number_or_word(old[p].split("|")[3].strip()) == t.MATCHED[p] if "um above" not in now else p in old:
        line = old[p]  # a row that is right stays as it is written
    rows.append(line)
def replaced(section, rows):
    found = list(row.finditer(section))
    assert section[found[0].start():found[-1].end()].count("\n") == len(found) - 1
    return section[:found[0].start()] + "\n".join(rows) + section[found[-1].end():]
first = replaced(text[a:b], rows)
old = {m.group(1): m.group(0) for m in row.finditer(text[b:c])}
rows = []
for p in [*t.EXPORTED, *t.OFF_ON_EXPORTS]:
    was = "off" if p == t.ITS_COPY else said(of_matched[p])
    now = "off" if p in t.OFF_ON_EXPORTS else said(t.EXPORTED[p])
    rows.append(f"| `{p}` | {was} | {now} |")
second = replaced(text[b:c], rows)
path.write_text(text[:a] + first + second + text[c:], encoding="utf-8")
print("written")
