"""Resolve the clashes of the two pieces of work: python resolve.py ROOT.  ours = the deeper beds, theirs = the camera.  Every clash is found by a phrase; one that no rule knows stops the script."""
import re, sys
from pathlib import Path
ROOT = Path(sys.argv[1])
CLASH = re.compile(r"<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n", re.S)


def cl_first(o, t): return "- Side trees by one rule for every size, three beds in lines between\n   them, four forms of the OCTA instrument, and a preset,\n".replace("- Side", " - Side", 1)


def cl_read(o, t):
    a = t.replace("   - **The vessels were mended after those readings** and the numbers of\n     the preset set anew, so none of them is of what the package builds\n     now. A line stands", "   - **The vessels were mended after those readings** and the numbers of\n     the preset set anew, so none of them is of what the package builds\n     now. The two deeper beds were grown then, and the drawn vessels did\n     not turn away from the horizontal. A line stands")
    assert a != t; b = a.replace("     way of its vessels. ``RetinalVasculature``", "     way of its vessels. ``vnv_capillary_report`` refuses a network with\n     side trees that it is given (``--networks``): its rows were set on\n     beds without them. ``RetinalVasculature``"); assert b != a; return b


def md13(o, t): i = o.index("**What this section gives of fields with side trees**"); return t + "\n" + o[i:]


def since(o, t):
    a = t.replace("faults of the rules, and 12.15 of [model.md](model.md) describes the rules without them. A field\nholds other vessels", "faults of the rules, and 12.15 of [model.md](model.md) describes the rules without them. And the\ndrawn vessels turn a little away from the horizontal through the fovea since, and the two deeper\nbeds are laid in lines about crowns. A field holds other vessels"); assert a != t; return a


ours, theirs = (lambda o, t: o), (lambda o, t: t)
RULES = [("Side trees by one rule for every size", cl_first), ("3 of 6 called a", cl_read), ("**Tests and documents.**", ours), ("How real it looks, as far as that was tested", theirs), ("# all tests (", ours), ("scans --eyes 12``) took", ours), ("**Real OCTA pictures behind the numbers of the instrument.**", theirs), ("skipped and the others pass", ours), ("with nothing in the cache", ours), ("One of its seven presets was", theirs), ("The test suite (", ours), ("surfaces between the layers of that retina", md13), ("instrument (section 7.8). *Beds with side trees and lines*", theirs), ("that need the data are skipped", ours), ("tests of the package 214", ours), ("**The vessels have been mended since.**", since)]
left = 0
for f in ("CHANGELOG.rst", "CLAUDE.md", "README.rst", "docs/model.md", "docs/validation.md"):
    p = ROOT / f; text = p.read_text(); done = []

    def one(m):
        o, t = m.group(1), m.group(2)
        for phrase, rule in RULES:
            if phrase in o and phrase in t: done.append(phrase[:40]); return rule(o, t)
        global left; left += 1; print("NOT KNOWN in", f, "::", o[:300]); return m.group(0)
    p.write_text(CLASH.sub(one, text)); print(f, len(done), done)
sys.exit(1 if left else 0)
