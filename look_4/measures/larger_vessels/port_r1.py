"""The numbers of the bed R1 with its patches into the package"""
from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def change(path, pairs):
    p = WT / path; t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (path, t.count(a), a[:80]); t = t.replace(a, b)
    p.write_text(t)
change("src/vivarium_eye_vessels/retina/bed_params.py", [
('''    middle_line_lumen=0.44,
''', '''    middle_line_lumen=0.44,
    # relative: a line of this bed is narrower by this at its inner edge, and mm over which
    # that fades. The bed fades in outwards, so that the gaps between the lines of the deep bed
    # are clear beside the dark middle, as those of published pictures are
    middle_line_edge_lumen=-0.9,
    middle_line_edge_lumen_mm=0.45,
'''),
('''    # was. A deep slab in which the bed shows in patches has a ground that is grey in one place
    # and dark in the next, as that of published pictures is; the spread was chosen by readers,
    # AI vision models, on such pictures
    middle_patch_sd=0.85,
    middle_patch_lengths=(0.4, 1.6),
    middle_patch_lumens=(0.22, 1.5),
''', '''    # was. A deep slab in which the bed shows in patches has a ground that is grey in one place
    # and dark in the next, as that of published pictures is; the spread was chosen by readers,
    # AI vision models, on such pictures (see deep_patch_sd)
    middle_patch_sd=1.1,
    middle_patch_lengths=(0.3, 1.6),
    middle_patch_lumens=(0.08, 2.0),
'''),
("    deep_line_amount=0.92,\n", "    deep_line_amount=0.94,\n"),
('''    # which it goes over to that of the bed
    deep_line_edge_between=0.105,
''', '''    # which it goes over to that of the bed. Beside the dark middle published pictures of the
    # deep slab have wider meshes than farther out
    deep_line_edge_between=0.125,
'''),
("    deep_line_gap=0.7,\n", "    deep_line_gap=0.85,\n"),
('''    # standard deviation of the logarithm of the lumens of the deep bed from place to place,
    # its crowns among them, and mm: the wavelengths of that
    deep_patch_sd=0.101,
    deep_patch_lengths=(0.448, 1.12),
''', '''    # standard deviation of the logarithm of the lumens of the deep bed from place to place,
    # its crowns among them, and mm: the wavelengths of that. Readers, AI vision models, who
    # called pictures of the deep slab real or simulated took those with stronger patches in
    # this bed and in the intermediate one for real more often, in two tests of eight readers
    # each: 15 of 32 pictures, and 9 of 32 with the patches of before (0.85 there and 0.1 here)
    deep_patch_sd=0.224,
    deep_patch_lengths=(0.25, 1.1),
'''),
("    crown_wander_deg=10.0,\n    crown_bend_deg=45.0,\n", "    crown_wander_deg=14.0,\n    crown_bend_deg=60.0,\n"),
])
change("src/vivarium_eye_vessels/retina/crowns.py", [("wander_deg: float = 10.0 ", "wander_deg: float = 14.0 "), ("bend_deg: float = 45.0 ", "bend_deg: float = 60.0 ")])
change("tests/test_retina_bed_params.py", [("    middle_line_lumen 0.44\n", "    middle_line_lumen 0.44\n    middle_line_edge_lumen -0.9\n    middle_line_edge_lumen_mm 0.45\n"), ("    middle_patch_sd 0.85\n    middle_patch_lengths 0.4 1.6\n    middle_patch_lumens 0.22 1.5\n", "    middle_patch_sd 1.1\n    middle_patch_lengths 0.3 1.6\n    middle_patch_lumens 0.08 2.0\n"), ("    deep_line_amount 0.92\n", "    deep_line_amount 0.94\n"), ("    deep_line_edge_between 0.105\n", "    deep_line_edge_between 0.125\n"), ("    deep_line_gap 0.7\n", "    deep_line_gap 0.85\n"), ("    deep_patch_sd 0.101\n    deep_patch_lengths 0.448 1.12\n", "    deep_patch_sd 0.224\n    deep_patch_lengths 0.25 1.1\n"), ("    crown_wander_deg 10.0\n    crown_bend_deg 45.0\n", "    crown_wander_deg 14.0\n    crown_bend_deg 60.0\n")])
