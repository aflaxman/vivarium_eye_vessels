"""K2: the ironing leaves the wide vessels where the map brings them, and the thinner ones hang on them."""
import subprocess
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
path = WT / "src/vivarium_eye_vessels/retina/wiring.py"
text = subprocess.run(["git", "-C", str(WT), "show", "HEAD:src/vivarium_eye_vessels/retina/wiring.py"], capture_output=True, text=True, check=True).stdout


def put(old, new):
    global text
    assert text.count(old) == 1, (text.count(old), old[:100])
    text = text.replace(old, new)


put(
    """    height. The second sum has the rows alone at which both segments are of such vessels.

    A row of ``stays`` keeps its place. ``outside`` says how far (mm) places lie outside the
""",
    """    height. The second sum has the rows alone at which both segments are of such vessels.

    A wider vessel, whose course the growth engine has pulled straighter already, keeps its
    course: both ends of every segment of it stay where they are. The thinner ones hang on it
    and do not pull it. (A row of a wide vessel is held by the tissue alone, and a thin branch,
    which is stiff, would draw it aside and lay a corner into the wide one.) A row of ``stays``
    keeps its place as well. ``outside`` says how far (mm) places lie outside the
""",
)
put(
    """    # a row at which no such segment begins or ends keeps its place to the last bit
    bends = np.zeros(n, dtype=bool)
    bends[np.r_[parent[at], at, main[at]]] = True
""",
    """    # a row at which no such segment begins or ends keeps its place to the last bit, and so
    # does either end of every segment of a wider vessel
    bends = np.zeros(n, dtype=bool)
    bends[np.r_[parent[at], at, main[at]]] = True
    wide = has[2e3 * radius[has] > widest]
    bends[np.r_[parent[wide], wide]] = False
""",
)
put(
    """       ``side_tree_course_mm``, which the tissue holds at these places. The roots and what lies
       on the nerve head stay. Everything below reads the places to which that comes, and
       nothing the places of the node table. With ``side_tree_course_mm`` 0 nothing is ironed.
""",
    """       ``side_tree_course_mm``, which the tissue holds at these places. The roots, what lies
       on the nerve head and every wider vessel stay. Everything below reads the places to
       which that comes, and nothing the places of the node table. With ``side_tree_course_mm``
       0 nothing is ironed.
""",
)
path.write_text(text, encoding="utf-8")
path = WT / "src/vivarium_eye_vessels/retina/bed_params.py"
text = path.read_text(encoding="utf-8")
a = text.index("    # um of lumen: the widest vessels that are ironed all along; a wider one is where it turns\n")
b = text.index("    side_tree_course_um=32.0,", a)
text = (
    text[:a]
    + """    # um of lumen: the widest vessels that are ironed. A wider one keeps its course, and the
    # thinner ones that leave it hang on it. Both were set on pictures: between two branches a
    # larger vessel turns by more than 80 degrees within 0.12 mm as seldom as in published
    # pictures of 3 mm, where without this it did so two to three times as often; and with
    # wider ones ironed as well a picture is less like those in the statistics of its
    # structures of 0.1 to 0.3 mm
"""
    + text[b:]
)
path.write_text(text, encoding="utf-8")
