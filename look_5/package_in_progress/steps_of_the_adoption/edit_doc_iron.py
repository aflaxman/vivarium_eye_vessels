"""docs/model.md: the ironing with wide vessels (run once, from the tree)"""
p="docs/model.md"; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("The bending length of the elastic rods as which the courses of the thinner drawn vessels are ironed after that, and the widest lumen of the vessels that are (12.6); with 0 mm none is. |",
  "The bending length of the elastic rods as which the courses of the drawn vessels are ironed after that, and the lumen up to which a vessel has it whole; a wider one has it times the square of this over its lumen (12.6). With 0 mm none is ironed. |")
r("""nothing towards the avascular zone and the nerve head. Then the courses of the vessels with a
  lumen of at most `side_tree_course_um` are *ironed* (below). Kept is what has an average lumen
  of `side_tree_keep_um`, near the fovea as far from it.""",
"""nothing towards the avascular zone and the nerve head. Then the courses of the vessels are
  *ironed* (below). Kept is what has an average lumen
  of `side_tree_keep_um`, near the fovea as far from it.""")
a=s.index("**The ironing** (`wiring.ironed`)."); b=s.index("For the default eye the node table has 60,939 rows.")
s=s[:a]+"""**The ironing** (`wiring.ironed`). A vessel of the growth engine follows the edges of its tissue
mesh, and the geometry of the node table pulls a wide one straight over 0.4 mm and more but lets
a thin one keep its corners (section 6). In a picture of 3 mm such a vessel is a row of straight
pieces, and here and there a wide one has a sharp step. Before anything is kept or thinned the
vessels are therefore laid anew, each as an elastic rod of a bending length L that the tissue
holds where the map has brought it. L is `side_tree_course_mm` up to a lumen of
`side_tree_course_um`, and for a wider vessel that times the square of `side_tree_course_um` over
its lumen: 0.077 mm at 40 um, 0.049 mm at 50 um. The places are those with the least sum of
h d^2 over the rows, d being how far a row lies from its place and h half of the length of the
segments that meet there, and of L^4 (t' - t)^2 / l over the rows, t and t' being the directions
of the segments before and beyond a row and l their mean length. Beyond a row the course goes on
in its widest child, and in the straightest of those alike, so it is smooth on the main way
through a fork, and a side branch hangs on it by a hinge. A zigzag of the wavelength w keeps
1 / (1 + (2 pi L / w)^4) of its height: in a thin vessel 0.5 % over 0.2 mm, 7 % over 0.4 mm and
56 % over 0.8 mm, in one of 50 um 15 %, 74 % and 98 %. A root and what lies on the nerve head stay. Where the balance would
make two vessels of one type cross, or bring a row into the avascular zone, the rows there fall
back to their places and those beside them half the way, by a row more in every round until none
does. It is one sparse linear system, solved directly, and takes about a second for an eye. In
eleven eyes the rows of the vessels of up to 32 um were moved by 7.4 to 7.8 um in the median,
those of the wider ones by 1.4 to 1.8 um, and none by more than 103 um; 34 pairs of arteries or of
veins would have crossed, and none did after fewer than one row in a thousand had fallen back. An
artery and a vein may come to cross, or cross no more: on the two grown eyes of the tests the
kept ones do so CROSS_MAP times by the map alone and CROSS_IRON times when they are ironed.

The two numbers were set on pictures. Between two branches the larger vessels of four published
pictures of the superficial slab turn by more than 60 degrees within 0.12 mm at 0.090, 0.046 and
0.029 places a mm (vessels traced at three levels of brightness, the last the widest), those of
nine eyes of the model at 0.093, 0.044 and 0.026; before the wider ones were ironed as well the
widest did so at 0.044. Over that way the widest turn by 9.3 degrees in the root mean square, in
published pictures by 9.8, and by 8.7 where L falls with the lumen itself and not with its square.

"""+s[b:]
open(p,"w").write(s)
