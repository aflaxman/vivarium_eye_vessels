import pathlib
p = pathlib.Path("/dev/shm/next/docs/model.md"); t = p.read_text()
def swap(old, new, count=1):
    global t; assert t.count(old) == count, (old[:80], t.count(old)); t = t.replace(old, new)
i = t.index("**The ironing** (`wiring.ironed`)."); j = t.index("For the default eye the node table has 60,939 rows.", i)
t = t[:i] + """**The ironing** (`wiring.ironed`). A vessel of the growth engine follows the edges of its tissue
mesh, and the geometry of the node table pulls a wide one straight over 0.4 mm and more but lets
a thin one keep its corners (section 6). In a picture of 3 mm such a vessel is a row of straight
pieces, and here and there a wide one goes up a stair of right angles. Before anything is kept or
thinned the vessels are therefore laid anew, each as an elastic rod of a bending length L that the
tissue holds where the map has brought it: of all places those with the least sum of h d^2 over
the rows, d being how far a row lies from its place and h half of the length of the segments that
meet there, and of L^4 (t' - t)^2 / l over the rows, t and t' being the directions of the segments
before and beyond a row and l their mean length. A vessel with a lumen of at most
`side_tree_course_um` has the L `side_tree_course_mm` all along. A wider one bends freely, L being
0, but where it turns sharply: with s the degrees by which it turns at a row, at the row before it
and at the one beyond, added, L is there the share of `side_tree_course_mm` that s has gone from 60
to 110 degrees. Beyond a row the course goes on in its widest child, and in the straightest of
those alike, so it is smooth on the main way through a fork, and a side branch hangs on it by a
hinge. A zigzag of the wavelength w keeps 1 / (1 + (2 pi L / w)^4) of its height: in a thin vessel
0.5 % over 0.2 mm, 7 % over 0.4 mm, 56 % over 0.8 mm. A root and what lies on the nerve head stay.
Where the balance would make two vessels of one type cross, or bring a row into the avascular
zone, the rows there fall back to their places and those beside them half the way, by a row more
in every round until none does. It is one sparse linear system, solved directly, and takes about
a second for an eye. In eleven eyes the thinner rows were moved by 7.1 to 7.7 um in the median and
by 100 um at the most; of the wider ones within 3 mm of the fovea 17 to 22 % were moved, by 6 to
9 um in the median and by 82 um at the most. 89 pairs of arteries or of veins would have crossed,
and none did after fewer than one row in a thousand had fallen back. An artery and a vein may come
to cross, or cross no more: on the two grown eyes of the tests the kept ones do so CROSS_MAP times
by the map alone and CROSS_IRON times when they are ironed.

The numbers were set on pictures. Between two branches the larger vessels of four published
pictures of the superficial slab turn by more than 80 degrees within 0.12 mm at 0.036, 0.023 and
0.010 places a mm (vessels traced at three levels of brightness), those of nine eyes of the model
at 0.054, 0.058 and 0.018 without any ironing. By more than 60 degrees they turn at 0.090, 0.046
and 0.029 places in the published pictures, at 0.105, 0.056 and 0.043 in the nine eyes where thin
vessels alone are ironed and at 0.090, 0.062 and 0.042 with the rule for wide ones. That wide
vessels keep the rest of their corners was chosen by 112 numbers of the texture of a picture, the
energy, the unevenness and the directions of its structures of 20 to 320 um: the larger vessels of
published pictures are no smooth arcs either, and with vessels of every width ironed all along the
structures of 0.1 to 0.3 mm of a picture kept one direction at a place where those of the published
pictures have others beside it.

""" + t[j:]
swap("  where eddies turn them, arch past it, wind beside them, are ironed to arcs, lose ends\n", "  where eddies turn them, and wind beside them, are ironed to arcs where they are thin, lose ends\n")
p.write_text(t)
