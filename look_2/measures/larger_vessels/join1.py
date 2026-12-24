from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/joined")
def change(path, pairs):
    p = WT / path; s = p.read_text(encoding="utf-8")
    for a, b in pairs:
        assert s.count(a) == 1, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8")
change("docs/validation.md", [
    ('''**The pictures of the package are those of that work.** Its networks are the same to the last bit:
three fields of the eyes 12 and 2003, built with `side_trees` 1 and nothing else said. Under its
camera 15 scans, of the eyes 12, 2008 and 6001 with five seeds each, have the same numbers within
what the seed of a scan changes. In those scans,''', '''**The pictures of the package were those of that work when it came into the package.** Its networks
were the same to the last bit: three fields of the eyes 12 and 2003, built with `side_trees` 1 and
nothing else said. Under its camera 15 scans, of the eyes 12, 2008 and 6001 with five seeds each,
had the same numbers within what the seed of a scan changes. In those scans,'''),
    ('''0 there since, which leaves these numbers as they are (7.1).

**Blind readings.**''', '''0 there since, which leaves these numbers as they are (7.1).

**The vessels have been mended since.** Lines that ran through a vessel, capillaries close beside
wide arteries, ends of drawn vessels that turned back and steps in their lumens were faults of the
rules, and 12.15 of [model.md](model.md) describes the rules without them. A field holds other
vessels for it, so no number of this section and none of the readings below is of the vessels that
the package builds now. The settings were not chosen anew after it.

**Blind readings.**'''),
    ('''  the last three stages followed, the last of them with exactly the vessels and the camera that
  are in the package. In each''', '''  the last three stages followed, the last of them with the vessels and the camera as they came
  into the package. In each'''),
])
change("src/vivarium_eye_vessels/octa/dataset.py", [
    ('''    "three tests, of which the last was made with exactly these numbers, saw two kinds of "
    "picture, and 6''', '''    "three tests, of which the last was made with exactly these numbers and with vessels "
    "whose rules were mended since, saw two kinds of picture, and 6'''),
])
change("tests/test_octa_dataset.py", [
    ('''    "three tests, of which the last was made with exactly these numbers, saw two kinds of "
    "picture, and 6''', '''    "three tests, of which the last was made with exactly these numbers and with vessels "
    "whose rules were mended since, saw two kinds of picture, and 6'''),
    ('''        "of which the last was made with exactly these numbers": (
            "Three tests with the last three stages followed, the last of them with exactly "
            "the vessels and the camera that are in the package."
        ),
''', '''        "of which the last was made with exactly these numbers": (
            "Three tests with the last three stages followed, the last of them with the "
            "vessels and the camera as they came into the package."
        ),
        "with vessels whose rules were mended since": "The vessels have been mended since.",
'''),
])
change("CLAUDE.md", [
    ("Thirteen build the beds of a field.", "Fourteen build the beds of a field."),
    ("- `tissue.py`: random numbers that are fixed", "- `doors.py`: what the numbers of a rule may be; it knows nothing of vessels.\n- `tissue.py`: random numbers that are fixed"),
])
change("README.rst", [("(326 parameters of the beds: how they grow,", "(325 parameters of the beds: how they grow,"), ("``bed_params`` (the 326 parameters of the beds)", "``bed_params`` (the 325 parameters of the beds)")])
change("CHANGELOG.rst", [
    ('''   - **Parameters.** The beds have 326 (432 numbers), 96 of them
     ``side_tree_*`` and 63 ``line_*``, the layers 78, and a model
     specification can set 569. ``tissue.STREAMS`` has 52 uses, fifteen
     of them of side trees and lines (52040 to 52054); 52020 to 52024 are
     not given out again.''', '''   - **Parameters.** The beds have 325 (430 numbers), 98 of them
     ``side_tree_*`` and 60 ``line_*``, the layers 78, and a model
     specification can set 568. ``tissue.STREAMS`` has 51 uses, fourteen
     of them of side trees and lines (52040 to 52054); 52020 to 52024 and
     52041 are not given out again. What the numbers of a rule may be
     one by one stands in a table (``retina/doors.py``).'''),
    ('''     has 95 entries for it and 583 in all, ``NOT_CLAIMED`` 20 lines
''', '''     has 95 entries for it and 583 in all, ``NOT_CLAIMED`` 21 lines
'''),
    ('''     No human grader has seen them in a blind test
''', '''     No human grader has seen them in a blind test
   - **The vessels were mended after those readings**, so none of them is
     of what the package builds now. A line stands on the wall at which
     it was cut, and what goes on from an end or ties a line is laid
     only where it crosses no piece that stands, where lines ran through
     vessels. The zone beside an artery that a grown bed keeps free is
     free in a bed in lines as well (``BedFields.free_beside_an_artery``,
     ``Banks.free``). The nearest wall of a vessel is the nearest, where
     it was that of the nearest axis. A branch keeps from the vessels of
     the other kind from its first step on. An end of a drawn vessel that
     turns against its own course goes, one that leaves its vessel
     backwards goes whole (``side_tree_end_leave_deg``), and a vessel
     keeps its lumen where such a branch went
     (``side_tree_lost_taper_um``). ``outline_mm`` of a field with side
     trees is the innermost closed way of its vessels.
     ``RetinalVasculature`` says in its log which layers the side trees
     put in force. ``line_lean_uneven``, ``line_lean_lengths`` and
     ``line_lean_vein`` are gone
   - **Labels under a drift.** Where the drift of the eye alone set two
     rows apart, what lies between them in the eye is drawn on the
     nearer row, for lines, strokes, calibres and the pieces that a
     policy asks one by one: a level capillary along the B-scans had no
     line at all in one scan of twelve. In a picture of more pixels than
     A-scans a line goes on from row to row. A break that an event makes
     stays one, and a scan without a drift has the labels that it had,
     to the byte
   - **Black in what is called visible.** ``visible_<slab>`` is of the
     picture before its display, and its entry says so. ``scans.parquet``
     has ``visible_black_<slab>``, the share of its pixels that are black
     in the exported picture (a fifth in the superficial slab of
     ``plex_3mm_matched``), and the README of a data set has the medians
     of its run and what makes a vessel black
   - **A shot knows its scene.** The record of a shot has ``field`` (the
     centre, the side and the A-scans) and ``scene_sha256``.
     ``labels.labels``, ``truth.shown`` and ``truth.shown_beyond`` refuse a
     shot of another preset, field, eye or set of vessels by what differs
     (``acquire.check_shot``), where they gave arrays that said nothing
   - **The drift of** ``plex_3mm_matched``. Its steps are not evened
     (``drift_even`` 0; the 0.28 of the search evened nothing). Its
     evidence says on which four of the five published pictures the step
     was read, at which size, and what the fifth gives. It hides the
     breaks of the events that the preset carries, which ``EVIDENCE``,
     ``NOT_CLAIMED`` and ``docs/model.md``, 13.10, say. The steps that the
     A-scans read are longer than those of the plan, 2.23 um for 1.97
     (13.5)
   - **The black of its scans** moves by 0.00263 V in the place of 0.01 V
     (``presets.RANDOMISER``): as many grey levels under its white as
     under that of ``plex_3mm``
   - **One table of the forms** (``presets.FORMS``, with
     ``OFF_BY_DEFAULT`` and ``forms_of``), and one reading of displaced
     A-scans for the acquisition and the labels
     (``acquire.parts_to_lay_again``, ``cell_in_parts``)
'''),
    ('''     were: their digests, pictures, maps and labels, not by a bit. The
     format versions
''', '''     were: their digests, pictures, maps and labels, not by a bit (the
     record of a shot has two entries more). The format versions
'''),
])
