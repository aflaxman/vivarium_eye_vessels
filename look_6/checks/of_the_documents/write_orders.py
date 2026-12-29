"""write_orders.py [write]: puts the paragraph with the tables of table_of_orders.py into docs/validation.md, 7.9, of S/mend, before
"*What was mended after the tests of 302 to 339.*"; a paragraph that stands there already is written anew."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import table_of_orders as t

S = Path("SCRATCH")
path = S / "mend/docs/validation.md"
FIRST = ("gaps between the lines that stay open near the inner edge, lines that begin there where 2.5 times as much drains, and a way round the fovea for 0.75 of the cost of one towards it", "the bed of 28 December", 105, "N3", "W3")
BEFORE = [
    ("a freer course of the ways", "the bed of 28 December", 104, "J4", "W3"),
    ("fewer feet at less even distances", "the bed of 28 December", 104, "H1", "W3"),
    ("ways that are smoothed for longer", "the bed of 28 December", 105, "N5", "W3"),
]
def pairs(rows): return [r.split("|") for r in rows]
head = "| The one version | The other | First in 48 orders |"
taken, not_taken, upper = t.table([FIRST] + t.TAKEN, head), t.table(BEFORE + t.NOT, head), t.table(t.UPPER, head)
speckle = {"more": (0, 48), "less": (13, 35)}
text = f"""**From that bed to the bed and the camera of now.** On 28 and 29 December twenty more comparisons were
made with the same six eyes in the same way, but with three to six versions at a time: eight new
readers for each saw the four published pictures as references and put the versions of every eye in
the order of their likeness to them. What was first became the base of the next. A row says in how
many of the 48 orders of a comparison the one version stands before the other (47 in the second row;
one order was lost). *What was taken*, of the deep slab:

{taken}

A brightness of its own, a grey ground, a speckle and a grain are numbers of the preset
([model.md](model.md), section 13.3), the others are of the bed (section 12.15 there). *What was
tried and not taken*, of the deep slab:

{not_taken}

A speckle of the deep slab 1.3 or 1.5 times as strong came behind that of now in all 48 orders, one
that was weaker by a fifth in 35 and one weaker by two fifths in 37. Of the 959 orders readers called
43 clear, 615 fairly clear and 301 nearly a guess.

*Of the superficial slab* readers saw the versions beside the published pictures of that slab:

{upper}

So the new vessels and the new camera are nearer to the published pictures there too, and the
brightness of its own for every small vessel is a gain in the one slab and a loss in the other. It is
taken from the top of the deep slab down for that reason alone ([model.md](model.md), section 13.4).

*What readers ask for in words is no guide*, here as above. Lines that wind, more links near the rim,
less even feet, a fainter grain of the dark middle and a haze at the feet were made because readers of
earlier comparisons had asked for them, and none was put before what it was to replace in more than
27 of 48 orders. Seven of the eight readers of one comparison asked for the fainter grain, and in the
next it came behind in 41 of 48.

*A fault of the drawing.* In the comparison of the signal, the wider spread and the weak soft grey, and
for the lines that run on through junctions, the grey at the feet of one version stood in all versions
of three of the six eyes. It changed the mean of a picture by 0.3 grey levels at the most. On the three
other eyes alone the four rows are 24 to 0, 23 to 1, 9 to 15 and 23 to 1.
"""
doc = path.read_text(encoding="utf-8")
START, END = "**From that bed to the bed and the camera of now.**", "*What was mended after the tests of 302 to 339.*"
if START in doc: doc = doc[: doc.index(START)] + doc[doc.index(END):]
assert doc.count(END) == 1
doc = doc.replace(END, text + "\n" + END)
print(text)
if "write" in sys.argv: path.write_text(doc, encoding="utf-8")
