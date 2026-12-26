import pathlib
W = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def edit(name, pairs):
    p = W / name; t = p.read_text()
    for a, b in pairs: assert t.count(a) == 1, (name, a[:80], t.count(a)); t = t.replace(a, b)
    p.write_text(t)
edit("README.rst", [("the PLEX Elite at 3 mm with 40 numbers set anew outside the package,\n", "the PLEX Elite at 3 mm with 46 numbers set anew outside the package,\n"), ("and with ten rules of the chain on that\n  are off in the others,", "and with thirteen rules of the chain on\n  that are off in the others,")])
edit("CLAUDE.md", [("in the last tests (eyes picked by the size of the dark middle) readers told eight simulated pictures from four published ones nearly every time; a single one among the four was picked by 2 of 8 readers in the superficial slab (by chance 1.6) and by 7 of 8 in the deep one (`docs/validation.md`, 7.9).", "in the last tests (eyes picked by the size of the dark middle) a single simulated picture among four published ones was held the least real by 4 of 16 readers in the superficial slab and by 7 of 16 in the deep one (by chance 3.2; `docs/validation.md`, 7.9).")])
edit("docs/validation.md", [("the ten forms that are off unless a", "the thirteen forms that are off unless a")])
edit("CHANGELOG.rst", [
("   ten forms of the OCTA instrument, and a preset, ``plex_3mm_matched``,\n", "   thirteen forms of the OCTA instrument, and a preset, ``plex_3mm_matched``,\n"),
("""     corners out that the edges of the tissue mesh of the engine give it; of the larger
     vessels of a picture as few turn sharply between two branches now as of the published
     ones.""", """     corners out that the edges of the tissue mesh of the engine give it. A wider one is
     ironed where it turns sharply, as on a stair of right angles, and nowhere else. A
     vessel of the node table is drawn from 18 um of lumen on (``side_tree_keep_um``)."""),
("""     layer model has a parameter more, ``sheet_level``, and six of its parameters have values
     that belong to side trees (``layers.SIDE_TREE_LAYERS``), which a field takes where none
     is given: with them the outline of the avascular zone is half as ragged.""", """     layer model has two parameters more, ``sheet_level`` and ``pit_oval``, and seven of its
     parameters have values that belong to side trees (``layers.SIDE_TREE_LAYERS``), which a
     field takes where none is given: with them the outline of the avascular zone is half as
     ragged, and the pit and the inner edges of the two deeper beds are wider than high."""),
("""   - **Parameters.** The beds have 419 (536 numbers), 109 of them ``side_tree_*``, 68
     ``line_*``, 50 of the two deeper beds in lines (``middle_*``, ``deep_line_*``,
     ``deep_edge_*``, ``deep_patch_*``), 24 ``crown_*`` and ``pathway_lumen``, the layers 78,
     and a model specification can set 662.""", """   - **Parameters.** The beds have 421 (539 numbers), 109 of them ``side_tree_*``, 68
     ``line_*``, two of the lumens of the superficial bed in lines, which go up and down from
     place to place (``superficial_patch_*``), 50 of the two deeper beds in lines
     (``middle_*``, ``deep_line_*``, ``deep_edge_*``, ``deep_patch_*``), 24 ``crown_*`` and
     ``pathway_lumen``, the layers 79, and a model specification can set 665."""),
("""   - **Ten forms of a preset**, each off by default (``octa/presets.py``, ``motion.py``,
     ``compose.py``, ``acquire.py``).""", """   - **Thirteen forms of a preset**, each off by default (``octa/presets.py``, ``motion.py``,
     ``compose.py``, ``acquire.py``). Three are of the static noise of a zone:
     ``Noise.clusters``, a part of it that is smooth over some 0.05 mm, so that the grain
     comes in clusters; ``Noise.rows``, a part that all A-scans of a row have in common; and
     ``Noise.thin_power``, by which it is fainter where the zone holds more tissue."""),
("""     ``Preset.removal_background``: it loses a background of its own in the place of those of
     the display.""", """     ``Preset.removal_background``: it loses a background of its own in the place of the local
     one of the display."""),
("""``plex_3mm`` with 40 numbers set
     anew, all ten forms on and tails""", """``plex_3mm`` with 46 numbers set
     anew, all thirteen forms on and tails"""),
("     100 entries for it and 588 in all, ``NOT_CLAIMED`` 25 lines\n", "     104 entries for it and 592 in all, ``NOT_CLAIMED`` 25 lines\n"),
("""     deep slab as in those pictures, as about one eye in five has it: eight pictures of the model
     beside four published ones they tell from them nearly every time, and in the deep slab every
     time; a single one among the four was picked out by two of eight readers in the superficial
     slab, where chance gives 1.6, and by seven of eight in the deep one. What differs is listed
     there, with the numbers of the pictures. The camera was set on scans of the same nine
     eyes, so that is no result on unseen ones. No human grader has seen the pictures in a
     blind test
""", """     deep slab as in those pictures, as about one eye in five has it: a single picture of the
     model among four published ones was held the least real of the five by 4 of 16 readers in
     the superficial slab and by 7 of 16 in the deep one, where chance gives 3.2; with the
     numbers that the package had before, by 4 of 16 (and a tie) and by 7 of 8. Eight pictures
     of an earlier version beside the four were told from them nearly every time. What differs
     is listed there, with the numbers of the pictures. The camera was set on scans of the same
     nine eyes, so that is no result on unseen ones. No human grader has seen the pictures in a
     blind test
""")])
