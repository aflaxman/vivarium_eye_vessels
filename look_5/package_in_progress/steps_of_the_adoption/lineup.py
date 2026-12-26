import textwrap
from pathlib import Path
def swap(path, pairs):
    p = Path(path); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:90])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
swap("docs/validation.md", [
("""in five has it so) and on scans of which the camera had been set. They told the superficial slab of
the model from the published ones nearly every time, and the deep one every time. The readers were
AI vision models: no ophthalmologist and no trained grader has judged a bed of either kind.
Everything above is said of the arterioles and venules of the eye, which the beds do not change.""",
"""in five has it so) and on scans of which the camera had been set. Eight simulated pictures beside
four published ones they told from them nearly every time in the superficial slab and every time in
the deep one; a single one among the four was picked out by two of eight readers in the
superficial slab, where chance gives 1.6, and by seven of eight in the deep one. The readers were
AI vision models: no ophthalmologist and no trained grader has judged a bed of either kind.
Everything above is said of the arterioles and venules of the eye, which the beds do not change."""),
("""published picture and 60 of 64 of a simulated one were right. **So a superficial picture of the
model beside published ones is told from them nearly every time**, and all eight readers knew
which kind is real. The evened greys had hidden a part of what tells it.
""", """published picture and 60 of 64 of a simulated one were right. **So eight superficial pictures of
the model beside four published ones are told from them nearly every time**, and all eight readers
knew which kind is real. The evened greys had hidden a part of what tells them.
"""),
("""*A fault of the older tests.* One of the published pictures""", """*One picture among four.* In the tests above eight simulated pictures lay beside the four published
ones, and four of the eight readers of the last test of the superficial slab wrote that they had
sorted the pictures into two families. So two more tests of 26 December gave each of eight new
readers the four published pictures of a slab and a single simulated one, of another eye for each
reader, all with the greys that they have. In the superficial slab the simulated picture was held
the least real of the five by two of the eight readers, where chance gives 1.6, and the most real
by two; six called it real, and 19 of the 32 calls of a published picture were real. In the deep
slab it was held the least real by seven of the eight, and all eight called it simulated, each with
little certainty (54 to 66 of 100). **So these readers do not tell one superficial picture of the
model from published ones, or seldom: it is their likeness to each other that tells many of them.
One deep picture they do tell.** Eight readers are few: had each of them picked the superficial one
out with a chance of one half, two or fewer would have done so in one test of seven. And the nine
pictures are alike by a count as well: they are nominal scans, all with the same settings, and the
greys of their vessels differ between them a quarter as much as between the published ones, which
come from four articles, where their fine net and their larger vessels differ as much.

*A fault of the older tests.* One of the published pictures"""),
("""1. the grain of the dark middle, which all eight readers named, and all eight of the test before
   it first. It lies evenly up to the first vessel; that of the published pictures is dimmest
   inside the rim and lightest in the middle.""", """1. the grain of the dark middle, which all eight readers named, all eight of the test before it
   first, and all eight who saw one picture among four. It lies evenly up to the first vessel, in
   separate round dots; that of the published pictures is dimmest inside the rim, lightest in the
   middle and drawn out along the lines of the scan."""),
("""7. and, by a count that no reader made, a dark middle that is as high as it is wide:""", """7. soft grey bands in the published pictures in which the lines are lost, where a larger vessel of
   the superficial slab lies above, and pairs of lines like the two edges of such a vessel, which
   five of the eight readers who saw one picture among four missed in the simulated one;
8. and, by a count that no reader made, a dark middle that is as high as it is wide:"""),
("""What readers name is not always what they go by: changes that they had asked for in words came
last or next to last when they were made.
""", """What readers name is not always what they go by: changes that they had asked for in words came
last or next to last when they were made. And it is not always a sign of the model: where one
simulated picture lay among four, readers wrote of published superficial pictures, which they took
for simulated ones, what others had written of simulated ones: fine vessels like short combed
strokes of one width, larger vessels of one width at even distances, links that close rings.
"""),
])
s = Path("docs/model.md").read_text(encoding="utf-8")
i = s.index("**With side trees and lines** few of the quantities"); j = s.index("\n\n", i); para = " ".join(s[i:j].split())
old = "in the last tests the pictures of the superficial slab nearly every time and those of the deep slab every time. "
assert para.count(old) == 1
para = para.replace(old, "where eight simulated pictures lay beside four published ones, in the superficial slab nearly every time and in the deep slab every time. A single simulated picture among the four was picked out no more often than by chance in the superficial slab (by two of eight readers) and by seven of eight in the deep one. ")
s = s[:i] + "\n".join(textwrap.wrap(para, 100, break_long_words=False, break_on_hyphens=False)) + s[j:]
Path("docs/model.md").write_text(s, encoding="utf-8")
swap("README.rst", [("""about one eye in five has it. They told the superficial pictures of the model from the
published ones nearly every time and the deep ones every time. No reader has seen other fields
(`docs/validation.md <docs/validation.md>`__, section 7.9).""", """about one eye in five has it. Eight pictures of the model beside four published ones they told
from them nearly every time, and in the deep slab every time. A single one among the four was
picked out by two of eight readers in the superficial slab, where chance gives 1.6, and by seven
of eight in the deep one. No reader has seen other fields (`docs/validation.md
<docs/validation.md>`__, section 7.9).""")])
swap("CHANGELOG.rst", [("""deep slab as in those pictures, as about one eye in five has it: they tell a superficial
     picture of the model from the published ones nearly every time and a deep one every time. What
     differs""", """deep slab as in those pictures, as about one eye in five has it: eight pictures of the model
     beside four published ones they tell from them nearly every time, and in the deep slab every
     time; a single one among the four was picked out by two of eight readers in the superficial
     slab, where chance gives 1.6, and by seven of eight in the deep one. What
     differs""")])
swap("CLAUDE.md", [("""side by side readers still see two kinds: in the last tests (eyes picked for the size of their dark middle) they told the superficial pictures from published ones nearly every time and the deep ones every time (`docs/validation.md`, 7.9).""",
"""in the last tests (eyes picked for the size of their dark middle) readers told eight simulated pictures from four published ones nearly every time; a single one among the four was picked out by 2 of 8 readers in the superficial slab (chance gives 1.6) and by 7 of 8 in the deep one (`docs/validation.md`, 7.9).""")])
