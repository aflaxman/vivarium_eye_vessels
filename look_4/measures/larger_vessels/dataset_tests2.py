from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
p = WT / "tests/test_octa_dataset.py"
t = p.read_text()
def one(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80])
    t = t.replace(old, new)
one('''    times, near_um = device.foot_noise
    said.append((times, f"`foot_noise` = {times:g} over {near_um:g} um"))
''', '''    at_feet, near_um = device.foot_grey
    said.append((at_feet, f"`foot_grey` = {at_feet:g} V over {near_um:g} um"))
''')
a = t.index("def of_the_haze(*names: str) -> str:")
b = t.index("def the_steps_as_read(")
t = t[:a] + '''def of_the_feet(*names: str) -> str:
    """What the README of a data set says of the soft grey about the feet of the venules of a
    slab, of the presets of the run whose slabs have one."""
    return (
        "The soft grey of a slab without its projections about the feet of its venules "
        f"(`foot_grey` of {joined(names)}) lies where the venules that drain a bed rise from "
        "it, under its vessels and between them alike. It stands for the haze that published "
        "pictures show where deep capillaries gather, and says nothing of its cause. It is "
        "no vessel, and no label marks it. The picture before the removal (`raw/<slab>/`) "
        "has none."
    )


''' + t[b:]
one("of_the_haze(", "of_the_feet(", 2)
one('    "foot_noise": [3, 40],', '    "foot_grey": [0.3, 40],')
one("            foot_noise=(3.0, 40.0),", "            foot_grey=(0.3, 40.0),")
one('            "foot_noise",\n', '            "foot_grey",\n')
one("`removal_grey`, `removal_background`, `foot_noise`, `background_most`, ", "`removal_grey`, `removal_background`, `foot_grey`, `background_most`, ")
one("`forms.removal_background`, `forms.foot_noise`, `forms.background_most`, ", "`forms.removal_background`, `forms.foot_grey`, `forms.background_most`, ")
one("""    assert len(presets.FORMS) == 18
""", """    assert len(presets.FORMS) == 17
""")
one("assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 11", "assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 10")
one('''        "Seven more forms are rules that are off unless a preset has them, the first two of "
        "them, what the removal of projections takes from a slab and the grey that it leaves "
        "there, with two numbers each and the last, the drift of the eye, with three. "
        "`removal_loss` is the share of itself" in sentences(forms)
''', '''        "Eight more forms are rules that are off unless a preset has them, the last of them, "
        "the drift of the eye, with three numbers. `removal_loss` is the share of its own "
        "flow" in sentences(forms)
''')
one("    of_the_seven = [line for", "    of_the_eight = [line for")
one("    assert len(of_the_seven) == 1\n    assert sentences(of_the_seven[0])", "    assert len(of_the_eight) == 1\n    assert sentences(of_the_eight[0])")
p.write_text(t)
q = WT / "tests/test_octa_acquire.py"
s = q.read_text()
assert s.count("    assert len(dataclasses.fields(Preset)) == 38\n") == 1
s = s.replace("    assert len(dataclasses.fields(Preset)) == 38\n", "    assert len(dataclasses.fields(Preset)) == 37\n")
q.write_text(s)
