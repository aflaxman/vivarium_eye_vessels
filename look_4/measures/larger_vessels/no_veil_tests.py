"""The tests of the forms without the veil: seven forms."""
from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")

def edit(name, pairs):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    for old, new, times in pairs:
        assert text.count(old) == times, (name, text.count(old), old[:90])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")

def cut(name, start, end):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    assert text.count(start) == 1 and text.count(end) == 1, (name, text.count(start), text.count(end))
    a, b = text.index(start), text.index(end)
    assert a < b
    path.write_text(text[:a] + text[b:], encoding="utf-8")

edit("tests/octa_helpers.py", [
    ("A preset with the eight forms that are off by default all on is made here too", "A preset with the seven forms that are off by default all on is made here too", 1),
    ('''    """A preset with the eight forms that are off by default all on, each strong enough
    to be seen: a slab that loses a share of itself to the removal of projections, one that
    this removal leaves grey, one on which it leaves a veil and one that loses a background
    of its own, a local background and a wide one of the picture held at a level, the gaps
    of thin vessels and a drift of the eye."""
''', '''    """A preset with the seven forms that are off by default all on, each strong enough
    to be seen: a slab that loses a share of itself to the removal of projections, one that
    this removal leaves grey and one that loses a background of its own, a local background
    and a wide one of the picture held at a level, the gaps of thin vessels and a drift of
    the eye."""
''', 1),
    ('''        removal_veil=0.15,
        removal_veil_power=4.0,
        removal_veil_um=30.0,
''', "", 1),
    ('''    """The eight forms as the record of a shot and a data set name them, of a preset that
    has none of them on: the drift by its three numbers, what the removal takes, the grey
    that it leaves and the veil each with its power, and the veil with its length."""
''', '''    """The seven forms as the record of a shot and a data set name them, of a preset that
    has none of them on: the drift by its three numbers, what the removal takes and the
    grey that it leaves each with its power."""
''', 1),
    ('''        "removal_veil": 0.0,
        "removal_veil_power": 1.0,
        "removal_veil_um": 0.0,
''', "", 1),
])
F = "tests/test_octa_forms.py"
cut(F, "def veiled(device: Preset, veil: float", "def test_a_slab_without_its_projections_loses_a_background_of_its_own() -> None:")
cut(F, "def test_what_a_policy_reads_of_the_display_has_the_veil_about_a_vessel() -> None:", '@pytest.mark.parametrize("flow", [1.0, 0.6])\ndef test_what_a_policy_reads_of_the_display_has_the_grey_under_a_vessel(')
edit(F, [
    ('''"""The eight forms of the OCTA instrument that are off unless a preset has them: a slab
loses a share of itself to the removal of projections where a vessel lies above it
(``removal_loss``, by a power of its own), the removal leaves a grey there
(``removal_grey``, by another) and a soft veil about the widest vessels (``removal_veil``,
by a third), such a slab loses a background of its own (``removal_background``), the picture
is held at a level where its local background is taken
(``background_most``), it loses a second background over a wider reach
(``background_wide``), a thin vessel has gaps where no red cell passed (``gaps``), and the
eye drifts, so that every B-scan of a volume lies a little aside of the one before it
''', '''"""The seven forms of the OCTA instrument that are off unless a preset has them: a slab
loses a share of itself to the removal of projections where a vessel lies above it
(``removal_loss``, by a power of its own), the removal leaves a grey there
(``removal_grey``, by another), such a slab loses a background of its own
(``removal_background``), the picture is held at a level where its local background is
taken (``background_most``), it loses a second background over a wider reach
(``background_wide``), a thin vessel has gaps where no red cell passed (``gaps``), and the
eye drifts, so that every B-scan of a volume lies a little aside of the one before it
''', 1),
    ("that has the eight forms on with the others", "that has the seven forms on with the others", 1),
    ('''    bit; and so do the powers of a loss, of a grey and of a veil of 0, the length of such a
    veil and the reach of a background of which a slab loses nothing, on a device that
    removes the projections of its deep slab. Where nothing is removed, a loss takes
    nothing, no grey and no veil is left, and a slab loses the backgrounds of the
    display."""
''', '''    bit; and so do the powers of a loss and of a grey of 0 and the reach of a background of
    which a slab loses nothing, on a device that removes the projections of its deep slab.
    Where nothing is removed, a loss takes nothing, no grey is left, and a slab loses the
    backgrounds of the display."""
''', 1),
    ('''            removal_veil=amount,
            removal_veil_power=3.0,
            removal_veil_um=20.0,
''', "", 1),
    ("A scan and its labels with all eight forms on are a function", "A scan and its labels with all seven forms on are a function", 1),
    ("assert len(off) == 14 and", "assert len(off) == 11 and", 1),
    ('''        "removal_veil": 0.15,
        "removal_veil_power": 4.0,
        "removal_veil_um": 30.0,
''', "", 1),
    ('''        "removal_veil",
        "removal_veil_power",
        "removal_veil_um",
''', "", 1),
    ('''        ("preset", "removal_veil", -0.01, "takes a number from 0 to 1"),
        ("preset", "removal_veil", 1.01, "takes a number from 0 to 1"),
        ("preset", "removal_veil", (0.1, 2.0, 30.0), "takes"),
        ("preset", "removal_veil_power", 0.0, "takes a number above 0"),
        ("preset", "removal_veil_power", math.inf, "finite"),
        ("preset", "removal_veil_um", -1.0, "takes a number of 0 or more"),
        ("preset", "removal_veil_um", math.nan, "finite"),
''', "", 1),
    ('''        dataclasses.replace(device, removal_veil=0.3),
        dataclasses.replace(device, removal_veil=0.3, removal_veil_power=2.0),
        dataclasses.replace(device, removal_veil=0.3, removal_veil_um=20.0),
        dataclasses.replace(device, removal_veil_um=20.0),
''', "", 1),
    ('''        removal_veil=0,
        removal_veil_power=1,
        removal_veil_um=0,
''', "", 1),
    ('''    of_the_removal = ("removal_loss", "removal_grey", "removal_veil", "removal_background")
''', '''    of_the_removal = ("removal_loss", "removal_grey", "removal_background")
''', 1),
    ("len(presets.FORMS) == 21 and", "len(presets.FORMS) == 18 and", 1),
    ('''    for name in ("removal_loss", "removal_grey", "removal_veil"):
''', '''    for name in ("removal_loss", "removal_grey"):
''', 1),
    ('''    for name in ("removal_veil_um", "removal_background"):
        assert read[name] == getattr(device, name) != presets.FORMS[name].default
''', '''    assert read["removal_background"] == device.removal_background != (0.0, 0.0)
''', 1),
])
print("done")
