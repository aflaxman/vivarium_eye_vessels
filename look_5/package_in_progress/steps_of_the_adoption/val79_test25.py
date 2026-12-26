from pathlib import Path
def swap(path, pairs):
    p = Path(path); s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, s.count(old), old[:80])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8")
swap("docs/validation.md", [
("""graders and not ophthalmologists. In the tests of whole pictures all had one distribution of greys
outside the dark centre, were turned and mirrored at random, were enlarged three times and had a
black square over one corner. Every reader""", """graders and not ophthalmologists. In the tests of whole pictures all were turned and mirrored at
random, were enlarged three times and had a black square over one corner; and all but the last
test of the superficial slab gave the pictures of a test one distribution of greys outside the
dark centre. Every reader"""),
("""*The superficial slab.* Three tests of 26 December, eight readers each. In the first the pictures
of the numbers that the package had before were told apart by 0.75 and those of a version between
them and the numbers of now by 0.81; in the second that version by 0.79 and two others, whose
lines lie in a stricter order, by 1.00 each. In the third the numbers of now gave 0.88 and the
version between 0.80, no more than chance can part. The mean certainty that a picture is real was
55 of 100 for the new ones and 54 for the published ones, because four of the eight readers took
the simulated kind for the real one. **So side by side the two kinds are told apart by most
readers, and half of the readers do not know which one is real.**
""", """*The superficial slab.* Four tests of 26 December, eight readers each, the first three with evened
greys. In the first the pictures of the numbers that the package had before were told apart by
0.75 and those of a version between them and the vessels of now by 0.81; in the second that
version by 0.79 and two others, whose lines lie in a stricter order, by 1.00 each. In the third
the vessels of now gave 0.88 and the version between 0.80, no more than chance can part, and four
of the eight readers took the simulated kind for the real one. In the fourth test every picture
stood with the greys that it has. The vessels of now were told apart by 0.98 under the display
that the preset had before and by 0.97 under its display of now. The mean certainty that a picture
is real was 33 and 28 of 100 for them and 78 for the published ones, and 31 of 32 calls of a
published picture and 60 of 64 of a simulated one were right. **So a superficial picture of the
model beside published ones is told from them nearly every time**, and all eight readers knew
which kind is real. The evened greys had hidden a part of what tells it.

They had also hidden a fault that no reader of those tests named and that a count found: beside
the large vessels the fine net was too dark ([model.md](model.md), section 13.3, has the numbers).
The display was set anew against the greys of the published pictures as they are. That brought the
greys to theirs, and the readers of the fourth test part the two kinds as surely with it as
without it.
"""),
("""three readers of a test named that first. All tests of whole pictures up to the first of those
three of the superficial slab had this fault:""", """three readers of a test named that first. All tests of whole pictures up to the first of those
four of the superficial slab had this fault:"""),
("""**What still differs**, as the readers of the last test of either slab named it, with what was
counted of it. *In the superficial slab*, whichever kind a reader took for the real one:

1. fine vessels. In the published pictures long threads run side by side and are set across
   between two larger vessels like rungs, or leave one like barbs; in the simulated ones they are
   a net of closed uneven cells with thin dark patches. By the counts the lines 25 to 50 um from a
   larger vessel lie less square to it than in the published pictures;
2. vessels of middle width, of which the simulated pictures have too many, and which close loops
   where real ones run through: 1.3 mm per mm^2 of vessels 20 to 30 um wide, for 0.8 in the
   published ones;
3. the rim of the dark middle, which two or three parallel arcs close in the published pictures
   and loops and stubs in the simulated ones: 5.6 joints per mm of the rim for 4.2.
""", """**What still differs**, as the eight readers of the last test of either slab named it, with what
was counted of it. *In the superficial slab*:

1. vessels of middle width, some 15 to 30 um, which all eight named and three of them first. In
   the simulated pictures they keep one width, run from one larger vessel to the next or back to
   their own, so that they close rings of 0.3 to 0.7 mm, or end at their full width; in the
   published ones such a branch grows thin and dim within 0.2 to 0.3 mm and is lost in the net. By
   a count there are not more of them, 0.7 mm per mm^2 of vessels that look 20 to 30 um wide for
   0.8 in the published pictures: what differs is how they join and end;
2. the fine net, which all eight named and four of them first: short pieces of one width and one
   brightness, whose direction changes from patch to patch and does not follow from the vessels
   beside them. In the published pictures lines of 0.15 to 0.4 mm are set from one larger vessel
   to the next like rungs, or leave one like the teeth of a comb, in many greys. By the counts the
   lines 25 to 50 um from a larger vessel lie less square to it than in the published pictures;
3. the rim of the dark middle (all eight): round and smooth, a closed ring with arcs about it and
   a black band of 0.05 to 0.15 mm behind it, where the published ones have corners at which
   vessels arrive, breaks, and single hooks and loops;
4. the grain of the dark middle (all eight): it lies evenly up to the ring, where that of the
   published pictures is strongest in the middle, fades towards the ring and is drawn out along
   the lines of the scan;
5. the widest vessels (all eight): flat white with stepped edges, where the published ones are
   softer, greyer and mottled;
6. the course of the larger vessels (seven): they come from all four sides alike and have corners
   where no branch leaves, where those of the published pictures come from two opposite sides, in
   long waves that arch about the middle, and cross each other;
7. dark holes of 0.1 to 0.3 mm in the net (seven), though the table above counts as many dark
   places in the published pictures.
"""),
])
