import re
P = "SCRATCH/mend/docs/validation.md"
t = open(P, encoding="utf-8").read()
a = t.index("**What still differs**, as the readers of the last two tests name it.")
b = t.index("What readers name is not always what they go by: changes that they had asked for in words came\nlast or next to last when they were made.")
OLD = t[a:b]
NEW = """**What still differs**, as the readers of the two tests of 29 December name it. *In the superficial
slab* three of the eight had six or seven of their eight calls right. They wrote of the pictures of
the model:

1. the fine net: threads side by side at one distance over 0.1 to 0.5 mm like combed hair, of one
   width and one white;
2. the outline of the dark middle: closed and even, a polygon with straight sides of 0.3 to 0.5 mm;
3. the larger vessels: joined tip to tip or in rings, four or five of them meeting at one point,
   with side branches as straight as a ruler and edges that are too clean;
4. the grain of the dark middle: as strong at the rim as in the middle, and none in the black gaps
   just outside it, as if it had been laid into a mask (two readers with few calls right say so too).

The five others had none to four calls right. Of the sixteen pictures that they called simulated
thirteen are published ones. What made them hold a picture of the model for real were the steps of a
moving eye, ragged edges, a dark strip beside some of the vessels and twigs of every size that are
lost in the net. So such words are no sure sign of the model.

*In the deep slab* all eight describe the same two kinds, two of them under the wrong names. Of the
pictures of the model they say:

1. seven to thirteen places where vessels gather, alike and evenly spaced, some of them in a ring
   about the dark middle: stars whose arms grow wider and brighter into a white knot. The published
   pictures have one to four clear ones at the most, and no vessel brightens there;
2. vessels that are broken into dashes with blunt ends, where the published ones run on for 0.3 to 0.7
   mm;
3. hardly a closed loop, where the published pictures have loops, hooks and bends like an S from the
   rim to the corners, one labyrinth;
4. combs of three to eight lines side by side, and strokes that point inwards at the rim;
5. too wide a spread of width and of brightness from vessel to vessel, where most vessels of a
   published picture have one width and nearly one brightness;
6. round grey clouds beside the stars, and black gaps between the vessels.

Three of these six are what readers had chosen in the hours before, one step at a time: a brightness of
its own for every small vessel, the wide spread of it and the grey ground in patches. The changes of
7.12 were made after these tests and answer to the first, the second and the fourth of the deep list
and to the empty places at the rim of the superficial slab.

"""
t = t[:a] + NEW + t[b:]
open(P, "w", encoding="utf-8").write(t)
print(len(OLD.splitlines()), "->", len(NEW.splitlines()))
