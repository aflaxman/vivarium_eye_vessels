"""The parameters of the beds of the chosen version, made from those on GitHub (eca9c859)."""
import pathlib
WT = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/retina"); R = pathlib.Path("/dev/shm/next/src/vivarium_eye_vessels/retina")
t = (WT / "bed_params.py").read_text()
def swap(old, new):
    global t; assert t.count(old) == 1, (old[:60], t.count(old)); t = t.replace(old, new)
swap("    # side_tree_*, line_*, middle_*, crown_* and deep_line_*, deep_edge_*, deep_patch_*: the\n", "    # side_tree_*, line_*, middle_*, crown_* and deep_line_*, deep_edge_*, *_patch_*: the\n")
swap("""    # um of lumen: the widest vessels that are ironed. Both were set on pictures: between two
    # branches a larger vessel turns by more than 80 degrees within 0.12 mm as seldom as in
    # published pictures of 3 mm, where without this it did so two to three times as often; and
    # with wider ones ironed as well the widest of a picture turn less than those do
""", """    # um of lumen: the widest vessels that are ironed all along; a wider one is where it turns
    # sharply, from row to row to and fro as on a stair or round a corner, and nowhere else.
    # Both were set on pictures: between two branches a larger vessel turns by more than 80
    # degrees within 0.12 mm as seldom as in published pictures of 3 mm, where without this it
    # did so two to three times as often; and with wider ones ironed all along as well a picture
    # is less like those in the statistics of its structures of 0.1 to 0.3 mm
""")
swap("    side_tree_keep_um=25.3,\n", "    side_tree_keep_um=18.0,\n")
swap("    line_wander_deg=8.18,\n    line_wander_lengths=(0.50, 1.10),\n    line_wiggle_deg=26.5,\n", "    line_wander_deg=26.0,\n    line_wander_lengths=(0.25, 0.60),\n    line_wiggle_deg=20.0,\n")
swap("    line_lumen=1.07,\n", "    line_lumen=1.06,\n"); swap("    line_lumen_sd=0.224,\n", "    line_lumen_sd=0.14,\n"); swap("    line_lumen_tie=0.75,\n", "    line_lumen_tie=0.85,\n")
swap("""    line_waviness=0.21,
""", """    line_waviness=0.21,
    # standard deviation of the logarithm of the lumens of the superficial bed from place to
    # place, its lines and its ring among them, and mm: the wavelengths of that. Smoothed over
    # 0.2 and 0.3 mm the net between the larger vessels of four published pictures of the
    # superficial slab goes up and down over the field by 0.070 and 0.057 of its mean grey; it
    # did so by 0.041 and 0.029 in pictures of a model with even lumens
    superficial_patch_sd=0.12,
    superficial_patch_lengths=(0.8, 2.0),
""")
swap("    middle_line_lumen=0.75,\n", "    middle_line_lumen=0.84,\n")
swap("    deep_line_wander_deg=19.2,\n    deep_line_wander_lengths=(0.292, 0.65),\n    deep_line_wiggle_deg=17.5,\n", "    deep_line_wander_deg=26.0,\n    deep_line_wander_lengths=(0.20, 0.45),\n    deep_line_wiggle_deg=10.0,\n")
swap("    deep_line_lumen_sd=0.32,\n", "    deep_line_lumen_sd=0.25,\n")
(R / "bed_params.py").write_text(t)
l = (WT / "lines.py").read_text()
for old, new in (("    wander_deg: float = 8.18 ", "    wander_deg: float = 26.0 "), ("    wander_lengths: tuple[float, float] = (0.50, 1.10) ", "    wander_lengths: tuple[float, float] = (0.25, 0.60) "), ("    wiggle_deg: float = 26.5 ", "    wiggle_deg: float = 20.0 "), ("    lumen: float = 1.07 ", "    lumen: float = 1.06 "), ("    lumen_sd: float = 0.224 ", "    lumen_sd: float = 0.14 "), ("    lumen_tie: float = 0.75 ", "    lumen_tie: float = 0.85 ")): assert l.count(old) == 1, old; l = l.replace(old, new)
(R / "lines.py").write_text(l)
