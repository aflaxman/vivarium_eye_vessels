"""The numbers of the deep bed back from K2 to those of P1's family"""
from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def change(path, pairs):
    p = WT / path; t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (path, t.count(a), a[:80]); t = t.replace(a, b)
    p.write_text(t)
change("src/vivarium_eye_vessels/retina/bed_params.py", [
('''    # capillary lumens: a line in the open. A line that is thinner falls more often into the
    # gaps that a picture has where no red cell passed, and breaks there: with 0.87 a line of a
    # picture of the deep slab goes on for 0.2 mm in 0.34 of the cases, with this and the two
    # numbers below in 0.38, and in four published pictures in 0.33 to 0.41
    deep_line_lumen=1.13,
''', '''    # capillary lumens: a line in the open. With wider ones, 1.13, a line of a picture of the
    # deep slab goes on as far as in published pictures (for 0.2 mm in 0.38 of the cases, 0.33
    # to 0.41 there and 0.34 with this number), but every line is as bright as the next, and
    # readers, AI vision models, took such pictures for simulated ones in 57 of 64 cases and
    # those with this number for real ones in 28 of 32
    deep_line_lumen=0.87,
'''),
("    deep_line_lumen_along=0.3,\n    deep_line_lumen_tie=0.7,\n", "    deep_line_lumen_along=0.1,\n    deep_line_lumen_tie=1.0,\n"),
('''    # wavelengths of that, and degrees: the same over a short way. That lets a line turn by 21
    # degrees between two chords of 0.03 mm, as in four published pictures of the deep slab,
    # and keeps neighbours from lying side by side like combed hair: with 20.8 fine lines share
    # a direction more than in any of these, and readers, AI vision models, told such pictures
    # apart by it
''', '''    # wavelengths of that, and degrees: the same over a short way
'''),
("    deep_line_wiggle_deg=34.0,\n", "    deep_line_wiggle_deg=20.8,\n"),
("    crown_widest=1.75,\n", "    crown_widest=1.35,\n"),
("    crown_lumen=1.04,\n    crown_more=0.455,\n", "    crown_lumen=0.8,\n    crown_more=0.35,\n"),
("    crown_trunk_lumen=1.95,\n", "    crown_trunk_lumen=1.5,\n"),
])
change("src/vivarium_eye_vessels/retina/crowns.py", [("lumen: float = 1.04  # a branch", "lumen: float = 0.8  # a branch"), ("more: float = 0.455  # and so", "more: float = 0.35  # and so"), ("trunk_lumen: float = 1.95 ", "trunk_lumen: float = 1.5 "), ("widest: float = 1.75 ", "widest: float = 1.35 ")])
change("tests/test_retina_bed_params.py", [("    deep_line_lumen 1.13\n", "    deep_line_lumen 0.87\n"), ("    deep_line_lumen_along 0.3\n", "    deep_line_lumen_along 0.1\n"), ("    deep_line_lumen_tie 0.7\n", "    deep_line_lumen_tie 1.0\n"), ("    deep_line_wiggle_deg 34.0\n", "    deep_line_wiggle_deg 20.8\n"), ("    crown_widest 1.75\n", "    crown_widest 1.35\n"), ("    crown_lumen 1.04\n", "    crown_lumen 0.8\n"), ("    crown_more 0.455\n", "    crown_more 0.35\n"), ("    crown_trunk_lumen 1.95\n", "    crown_trunk_lumen 1.5\n")])
