"""The numbers of the bed K2 into bed_params.py, with what they rest on, and into the table of the tests"""
from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
p = WT / "src/vivarium_eye_vessels/retina/bed_params.py"; t = p.read_text()
def one(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)
one('''    # weight of the direction round the zone farther out, and mm over which it fades
    line_around=0.735,
    line_around_mm=0.639,
''', '''    # weight of the direction round the zone farther out, and mm over which it fades. The fine
    # lines of five published pictures of the superficial slab lean round the fovea out to the
    # corners: the mean of cos 2a, with a the angle from the circle about it, is 0.045 to 0.086
    # in six bands from the rim of the dark middle to 1.1 mm outside it, and 0.047 to 0.071 in
    # four of the deep slab. With these numbers it is 0.04 to 0.08 in pictures of the model;
    # with a weight of 0.735 that faded over 0.639 mm it was below 0.01 from 0.3 mm on
    line_around=1.5,
    line_around_mm=2.0,
''')
one('''    # picture of the deep slab, and is no measurement of its capillaries
    middle_line_lumen=0.585,
''', '''    # picture of the deep slab, and is no measurement of its capillaries
    middle_line_lumen=0.44,
''')
one("    deep_line_around=0.438,\n", "    deep_line_around=0.6,\n")
one('''    # capillary lumens: a line in the open; and standard deviation of the logarithm of the
    # factor by which the lumens of the lines stray
    deep_line_lumen=0.87,
    deep_line_lumen_sd=0.32,
    # mm along a line over which its strands share that factor, and share of its lumen that a
    # tie has; they stand here so that the two deeper beds do not take those of the
    # superficial bed
    deep_line_lumen_along=0.1,
    deep_line_lumen_tie=1.0,
''', '''    # capillary lumens: a line in the open. A line that is thinner falls more often into the
    # gaps that a picture has where no red cell passed, and breaks there: with 0.87 a line of a
    # picture of the deep slab goes on for 0.2 mm in 0.34 of the cases, with this and the two
    # numbers below in 0.38, and in four published pictures in 0.33 to 0.41
    deep_line_lumen=1.13,
    # standard deviation of the logarithm of the factor by which the lumens of the lines stray
    deep_line_lumen_sd=0.32,
    # mm along a line over which its strands share that factor, and share of its lumen that a
    # tie has; they stand here so that the two deeper beds do not take those of the
    # superficial bed
    deep_line_lumen_along=0.3,
    deep_line_lumen_tie=0.7,
''')
one('''    # binds a weak or a strong one. How many arms there are, on how many sides, how unlike the
    # crowns are and how far an arm bends was chosen by readers, AI vision models, who ordered
    # versions of the same eyes by their likeness to four published pictures of the deep slab:
    # they put crowns of few and bent arms, most of them on one side, before crowns of many.
''', '''    # binds a weak or a strong one. A crown is a brush: arms on one side of the foot, as many,
    # that fork so soon and so often that the lines which cross a circle of 0.05, 0.08, 0.11,
    # 0.15 and 0.2 mm about a gathering place are 3.8, 5.6, 7.4, 9.6 and 11.6 in the mean of
    # pictures of the model, and 3.6, 5.6, 8.0, 10.0 and 11.2 in that of four published pictures
    # of the deep slab. On how many sides the arms stand and how far they bend was chosen by
    # readers, AI vision models, who ordered versions of the same eyes by their likeness to
    # these pictures.
''')
one("    crown_arms=(6, 9),\n", "    crown_arms=(7, 10),\n")
one("    crown_unequal=0.5,\n", "    crown_unequal=0.45,\n")
one("    crown_trunks=0.15,\n", "    crown_trunks=0.3,\n")
one("    crown_clear=0.0302,\n    crown_free=0.035,\n", "    crown_clear=0.024,\n    crown_free=0.05,\n")
one("    crown_wander_deg=6.0,\n", "    crown_wander_deg=10.0,\n")
one("    crown_fork=(0.30, 0.70),\n    crown_fork_deg=(22.0, 42.0),\n", "    crown_fork=(0.12, 0.45),\n    crown_fork_deg=(18.0, 34.0),\n")
one("    crown_fork_again=0.568,\n", "    crown_fork_again=0.85,\n")
one("    crown_lumen=0.92,\n    crown_more=0.9,\n", "    crown_lumen=1.04,\n    crown_more=0.455,\n")
one("    crown_trunk_lumen=2.3,\n", "    crown_trunk_lumen=1.95,\n")
p.write_text(t)
q = WT / "tests/test_retina_bed_params.py"; t = q.read_text()
for a, b in (("line_around 0.735", "line_around 1.5"), ("line_around_mm 0.639", "line_around_mm 2.0"), ("middle_line_lumen 0.585", "middle_line_lumen 0.44"), ("deep_line_around 0.438", "deep_line_around 0.6"), ("deep_line_lumen 0.87", "deep_line_lumen 1.13"), ("deep_line_lumen_along 0.1", "deep_line_lumen_along 0.3"), ("deep_line_lumen_tie 1.0", "deep_line_lumen_tie 0.7"), ("crown_arms 6 9", "crown_arms 7 10"), ("crown_unequal 0.5", "crown_unequal 0.45"), ("crown_trunks 0.15", "crown_trunks 0.3"), ("crown_clear 0.0302", "crown_clear 0.024"), ("crown_free 0.035", "crown_free 0.05"), ("crown_wander_deg 6.0", "crown_wander_deg 10.0"), ("crown_fork 0.3 0.7", "crown_fork 0.12 0.45"), ("crown_fork_deg 22.0 42.0", "crown_fork_deg 18.0 34.0"), ("crown_fork_again 0.568", "crown_fork_again 0.85"), ("crown_lumen 0.92", "crown_lumen 1.04"), ("crown_more 0.9", "crown_more 0.455"), ("crown_trunk_lumen 2.3", "crown_trunk_lumen 1.95")):
    one(f"    {a}\n", f"    {b}\n")
q.write_text(t)
