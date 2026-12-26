from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def cut(name, begin, end, new):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    assert text.count(begin) == 1 and text.count(end) >= 1, (name, text.count(begin), text.count(end))
    a = text.index(begin)
    b = text.index(end, a)
    path.write_text(text[:a] + new + text[b:], encoding="utf-8")


cut(
    "docs/model.md",
    "**The ironing** (`wiring.ironed`). A vessel of the growth engine follows",
    "For the default eye the node table has 60,939 rows.",
    """**The ironing** (`wiring.ironed`). A vessel of the growth engine follows the edges of its tissue
mesh, and the geometry of the node table pulls a wide one straight over 0.4 mm and more but lets
a thin one keep its corners (section 6). In a picture of 3 mm such a vessel is a row of straight
pieces. Before anything is kept or thinned the vessels with a lumen of at most
`side_tree_course_um` are therefore laid anew, each as an elastic rod of the bending length L =
`side_tree_course_mm` that the tissue holds where the map has brought it: of all places those with
the least sum of h d^2 over the rows, d being how far a row lies from its place and h half of the
length of the segments that meet there, and of L^4 (t' - t)^2 / l over the rows of such vessels, t
and t' being the directions of the segments before and beyond a row and l their mean length. Beyond
a row the course goes on in its widest child, and in the straightest of those alike, so it is smooth
on the main way through a fork, and a side branch hangs on it by a hinge. A zigzag of the wavelength
w keeps 1 / (1 + (2 pi L / w)^4) of its height: 0.5 % over 0.2 mm, 7 % over 0.4 mm, 56 % over 0.8
mm. A root, what lies on the nerve head and every wider vessel stay where they are, and the thinner
ones that leave a wide one do not pull it. (Where they did, a branch, which is stiff, drew the row
of the wide vessel on which it hangs aside, by up to 82 um: in eleven eyes 439 rows of vessels wider
than 32 um within 3 mm of the fovea then turned by more than 60 degrees from one segment to the
next, and 28 do where the map brings them.) Where the balance would make two vessels of one type
cross, or bring a row into the avascular zone, the rows there fall back to their places and those
beside them half the way, by a row more in every round until none does. It is one sparse linear
system, solved directly, and takes about a second for an eye. In eleven eyes the thinner rows were
moved by 7.6 to 8.1 um in the median and by 103 um at the most. Seven pairs of arteries or of veins
would have crossed, and none did after fewer than one row in a thousand had fallen back. An artery
and a vein may come to cross, or cross no more; of the kept vessels of the two grown eyes of the
tests 161 and 154 pairs do by the map alone, and as many when they are ironed.

The numbers were set on pictures. Between two branches the larger vessels of four published
pictures of the superficial slab turn by more than 80 degrees within 0.12 mm at 0.036, 0.023 and
0.010 places a mm (vessels traced at three levels of brightness), those of nine eyes of the model
at 0.054, 0.058 and 0.018 without any ironing and at 0.043, 0.019 and 0.023 with it; by more than 60
degrees they turn at 0.090, 0.046 and 0.029 places in the published pictures and at 0.086, 0.045 and
0.030 in the nine eyes. That wide vessels keep the corners that they have was chosen by 112 numbers
of the texture of a picture, the energy, the unevenness and the directions of its structures of 20
to 320 um: the larger vessels of published pictures are no smooth arcs either, and with vessels of
every width ironed the structures of 0.1 to 0.3 mm of a picture kept one direction at a place where
those of the published pictures have others beside it.

""",
)
cut(
    "CHANGELOG.rst",
    "     corners out that the edges of the tissue mesh of the engine give it. A wider one is\n",
    "     vessel of the node table is drawn from 18 um of lumen on",
    """     corners out that the edges of the tissue mesh of the engine give it. A wider one keeps
     its course, and those that leave it hang on it and do not pull it. A
""",
)
