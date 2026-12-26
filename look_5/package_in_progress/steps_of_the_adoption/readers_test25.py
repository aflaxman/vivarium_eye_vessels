from pathlib import Path
def swap(path, pairs):
    p = Path(path); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:80])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
swap("README.rst", [
("""tests of nine eyes whose dark middle is as large in the deep slab as in those pictures, as
about one eye in five has it. Most readers told the superficial pictures of the model from the
published ones, and half of them took the simulated kind for the real one; every reader told
the deep ones from them every time. No reader has seen other fields (`docs/validation.md
<docs/validation.md>`__, section 7.9).""", """tests of nine eyes whose dark middle is as large in the deep slab as in those pictures, as
about one eye in five has it. They told the superficial pictures of the model from the
published ones nearly every time and the deep ones every time. No reader has seen other fields
(`docs/validation.md <docs/validation.md>`__, section 7.9)."""),
("""scans --eyes 12``) took 141 seconds, 113 of them for its network, and 0.7 GB on a four-core""",
 """scans --eyes 12``) took 146 seconds, 114 of them for its network, and 0.8 GB on a four-core"""),
("""vessels gather that are all alike, and bright pieces that end bluntly at the rim. What parts a
superficial one from the published ones is a net of closed uneven cells in the place of long
threads side by side, too many vessels of middle width, and loops and stubs along the dark
middle. The capillaries""", """vessels gather that are all alike, and bright pieces that end bluntly at the rim. Against a
superficial one they name vessels of middle width that keep their width, run from one larger
vessel to the next and close rings, a fine net of short pieces that does not follow from the
vessels beside it, a round smooth rim of the dark middle with an even grain up to it, and wide
vessels in flat white. The capillaries"""),
])
swap("docs/model.md", [
("""(section 7.9 there, which has the numbers of both kinds; the readers were AI vision models). Of
the superficial slab most readers of the last test told the two kinds apart, and half of them took
the simulated kind for the real one. What parts it from the published pictures is a net of closed
uneven cells, where those have long threads side by side that are set across between two larger
vessels like rungs; too many vessels of middle width; and loops and stubs along the dark middle.
The deep slab every reader told from the published pictures every time. What they name against it:
the grain of the dark middle, which lies evenly up to its rim; fine vessels that run side by side
at one distance and seldom join; places where vessels gather that are all alike, where real ones
are few and unequal and often a short trunk; lines of one width and one brightness; and bright
pieces that end bluntly at the rim. By a count its dark middle""", """(section 7.9 there, which has the numbers of both kinds; the readers were AI vision models): in
the last tests the pictures of the superficial slab nearly every time and those of the deep slab
every time. What readers name against a superficial picture: vessels of middle width that keep
their width, run from one larger vessel to the next and close rings, where a real branch grows
thin and dim and is lost in the net; a fine net of short pieces whose direction does not follow
from the vessels beside it, where real ones are set across between two larger vessels like rungs;
a round smooth rim of the dark middle, and a grain in it that lies evenly up to that rim; wide
vessels in flat white; and larger vessels that come from all four sides, where those of the
published pictures come from two. Against a deep one: the grain of the dark middle, which lies
evenly up to its rim; fine vessels that run side by side at one distance and seldom join; places
where vessels gather that are all alike, where real ones are few and unequal and often a short
trunk; lines of one width and one brightness; and bright pieces that end bluntly at the rim. By a
count its dark middle"""),
])
swap("CHANGELOG.rst", [
("""deep slab as in those pictures, as about one eye in five has it: most readers tell a
     superficial picture of the model from the published ones, and half of them take the
     simulated kind for the real one; every reader tells a deep one from them every time. What
     differs""", """deep slab as in those pictures, as about one eye in five has it: they tell a superficial
     picture of the model from the published ones nearly every time and a deep one every time. What
     differs"""),
])
swap("CLAUDE.md", [
("""in the last tests (eyes picked for the size of their dark middle) most told the superficial pictures from published ones, half of them the wrong way round, and all told the deep ones every time (""",
 """in the last tests (eyes picked for the size of their dark middle) they told the superficial pictures from published ones nearly every time and the deep ones every time ("""),
("it holds 0.4 to 0.7 GB", "it holds 0.4 to 0.8 GB"),
])
