import pathlib
WT = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/tests"); R = pathlib.Path("/dev/shm/next/tests")
t = (WT / "test_retina_bed_params.py").read_text()
def swap(old, new, count=1):
    global t; assert t.count(old) == count, (old[:80], t.count(old)); t = t.replace(old, new)
for old, new in (("    side_tree_keep_um 25.3\n", "    side_tree_keep_um 18.0\n"), ("    line_wander_deg 8.18\n    line_wander_lengths 0.5 1.1\n    line_wiggle_deg 26.5\n", "    line_wander_deg 26.0\n    line_wander_lengths 0.25 0.6\n    line_wiggle_deg 20.0\n"), ("    line_lumen 1.07\n", "    line_lumen 1.06\n"), ("    line_lumen_sd 0.224\n", "    line_lumen_sd 0.14\n"), ("    line_lumen_tie 0.75\n", "    line_lumen_tie 0.85\n"), ("    middle_line_lumen 0.75\n", "    middle_line_lumen 0.84\n"), ("    deep_line_wander_deg 19.2\n", "    deep_line_wander_deg 26.0\n"), ("    deep_line_wander_lengths 0.292 0.65\n", "    deep_line_wander_lengths 0.20 0.45\n"), ("    deep_line_wiggle_deg 17.5\n", "    deep_line_wiggle_deg 10.0\n"), ("    deep_line_lumen_sd 0.32\n", "    deep_line_lumen_sd 0.25\n")):
    try: swap(old, new)
    except AssertionError as e: print("not found", e)
swap("    line_waviness 0.21\n\n", "    line_waviness 0.21\n    superficial_patch_sd 0.12\n    superficial_patch_lengths 0.8 2.0\n\n")
swap("    assert len(defaults) == 419\n", "    assert len(defaults) == 421\n")
swap('OF_THE_DEEPER_BEDS_IN_LINES = """\n', 'OF_THE_SUPERFICIAL_BED_IN_LINES = ["superficial_patch_sd", "superficial_patch_lengths"]\nOF_THE_DEEPER_BEDS_IN_LINES = """\n')
swap('    prefixes += ("crown_", "pathway_lumen")\n', '    prefixes += ("superficial_patch_", "crown_", "pathway_lumen")\n')
i = t.index("    of_the_deeper_beds = [n for n in part"); print(t[i:i + 260])
swap("    assert len(part) == 1 + 24 + 6 + 79 + 68 + len(of_the_deeper_beds) + 23 + 2\n", '    assert [n for n in part if n.startswith("superficial_")] == OF_THE_SUPERFICIAL_BED_IN_LINES\n    assert len(part) == 1 + 24 + 6 + 79 + 68 + 2 + len(of_the_deeper_beds) + 23 + 2\n')
swap("""    rule of the trees, those of the superficial bed in lines, those in which the
""", """    rule of the trees, those of the superficial bed in lines with the two by which its lumens
    go up and down from place to place, those in which the
""")
swap("""        ("deep_patch_lengths", 0.36),
""", """        ("deep_patch_lengths", 0.36),
        ("superficial_patch_lengths", 0.8),
""")
(R / "test_retina_bed_params.py").write_text(t)
t = (WT / "test_vasculature_component.py").read_text()
swap('len(defaults["layers"]) == 78 and len(defaults["capillaries"]) == 419', 'len(defaults["layers"]) == 79 and len(defaults["capillaries"]) == 421')
swap("layers of their own, six parameters of the\n", "layers of their own, seven parameters of the\n"); swap("one of the six that is written", "one of the seven that is written"); swap("    assert len(of_side_trees) == 6\n", "    assert len(of_side_trees) == 7\n"); swap("where side trees put six other numbers in\n", "where side trees put seven other numbers in\n")
(R / "test_vasculature_component.py").write_text(t)
