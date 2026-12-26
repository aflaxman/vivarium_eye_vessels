"""Bring into the trial tree what GitHub's documents have and it lacks (it was copied before their last change)."""
import pathlib, re
WT = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole"); R = pathlib.Path("/dev/shm/next")
for f in ("CLAUDE.md", "docs/validation.md", "CHANGELOG.rst"): (R / f).write_text((WT / f).read_text())
t = (WT / "README.rst").read_text(); assert t.count("419 parameters of the beds") == 2; (R / "README.rst").write_text(t.replace("419 parameters of the beds", "421 parameters of the beds"))
old, new = (WT / "docs/model.md").read_text(), (R / "docs/model.md").read_text()
def passage(text, begin, end):
    i = text.index(begin); j = text.index(end, i); assert text.count(begin) == 1, begin; return text[i:j]
b, e = "Side by side the two kinds are still told apart (section 7.9\n", "**With a grown bed** what stands in the list below"
new = new.replace(passage(new, b, e), passage(old, b, e))
for a, c in (("The test suite (5,787 tests)", "The test suite (5,812 tests)"), ("Since then the 2,204 tests of the OCTA instrument", "Since then the 2,222 tests of the OCTA instrument")): assert new.count(a) == 1, a; new = new.replace(a, c)
(R / "docs/model.md").write_text(new)
p = R / "src/vivarium_eye_vessels/octa/dataset.py"; d = p.read_text(); w = (WT / "src/vivarium_eye_vessels/octa/dataset.py").read_text()
a = '    "scans of the same eyes. They told the superficial pictures of the model from the "\n    "published ones nearly every time, and the deep ones every time. What readers name "\n'; assert d.count(a) == 1
i = w.index('    "scans of the same eyes. Eight pictures of the model beside'); j = w.index('What readers name "\n', i) + len('What readers name "\n'); p.write_text(d.replace(a, w[i:j]))
