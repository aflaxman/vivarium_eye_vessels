import pathlib,re
W="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/"
def edit(f,pairs):
    p=pathlib.Path(W+f); t=p.read_text()
    for a,b,*n in pairs:
        n=n[0] if n else 1
        assert t.count(a)==n,(f,t.count(a),a[:110]); t=t.replace(a,b)
    p.write_text(t)
edit("tests/octa_helpers.py",[('''    """A preset with the eleven forms that are off by default all on''','''    """A preset with the ten forms that are off by default all on'''),('''level from, one with a blur of its own, one that loses a background of its own and one
''','''level from, one that loses a background of its own and one
'''),('''        removal_smooth_px=0.3,
''',''),('''    """The eleven forms as the record''','''    """The ten forms as the record'''),('''        "removal_smooth_px": None,
''',''),("A preset with the eleven forms that are off by default all on is made here too","A preset with the ten forms that are off by default all on is made here too")])
p=pathlib.Path(W+"tests/test_octa_forms.py"); t=p.read_text()
def put(a,b,n=1):
    global t
    assert t.count(a)==n,("forms",t.count(a),a[:110]); t=t.replace(a,b)
put('"""The eleven forms of the OCTA instrument that are off','"""The ten forms of the OCTA instrument that are off')
put('''(``removal_noise``), such a slab has a blur of its own (``removal_smooth_px``), loses a
background of its own
''','''(``removal_noise``), such a slab loses a background of its own
''')
put('''that has the eleven forms on with the others''','''that has the ten forms on with the others''')
put('''# goes with what the slab shows, the level and the share by which the noise is taken and left
# rougher, and the blur of the slab.
''','''# goes with what the slab shows, and the level and the share by which the noise is taken and
# left rougher.
''')
put('''    "removal_noise": (0.05, 0.8),
    "removal_smooth_px": 0.3,
}
''','''    "removal_noise": (0.05, 0.8),
}
''')
put('''    With the rest of what a removal can do the maps of the slab are smoothed with a sigma of
    its own; the grey is multiplied by the mean of the flow of the slab under a Gaussian, over
''','''    With the rest of what a removal can do
    the grey is multiplied by the mean of the flow of the slab under a Gaussian, over
''')
put('''    blur = more.get("removal_smooth_px", device.smooth_px)
    flow, tail, above = (merged(maps, blur) for maps in of_volumes.values())
''','''    flow, tail, above = (merged(maps, device.smooth_px) for maps in of_volumes.values())
''')
a=t.index("def test_a_blur_of_its_own_acts_on_the_slab_without_its_projections_alone() -> None:"); b=t.index("def test_a_slab_without_its_projections_loses_a_background_of_its_own() -> None:"); t=t[:a]+t[b:]
put('''    projections is displayed as by a device whose display has that local background and the
    same wide one; the slab from the inner surface, and the picture of the deep slab before the
''','''    projections is displayed as by a device whose display has that local background and no
    wide one; the slab from the inner surface, and the picture of the deep slab before the
''')
put('''    narrow = dataclasses.replace(display, local_background=(0.7, 20.0))
''','''    narrow = dataclasses.replace(
        display, local_background=(0.7, 20.0), background_wide=(0.0, 0.0)
    )
''')
put('''            removal_smooth_px=None if removal else 1.5,
''','')
put('''    Where nothing is removed, a loss takes nothing, no grey is left, the noise is what it is,
    and a slab has the blur and loses the
    backgrounds of every slab."""
''','''    Where nothing is removed, a loss takes nothing, no grey is left, the noise is what it is,
    and a slab loses the backgrounds of the display."""
''')
put('''    the same device whose software removes nothing, and which smooths every slab as the
    device smooths the one from which it removes them."""
''','''    the same device whose software removes nothing."""
''')
put('''    assert device.removal_smooth_px is not None
    nothing_removed = dataclasses.replace(
        with_slab(device, "deep", removal=False), smooth_px=device.removal_smooth_px
    )
''','''    nothing_removed = with_slab(device, "deep", removal=False)
''')
put('''    assert len(off) == 13 and''','''    assert len(off) == 12 and''')
put('''        "removal_smooth_px": 0.3,
''','')
put('''        "removal_smooth_px",
''','')
t,n=re.subn(r'        \("preset", "removal_smooth_px", [^\n]*\n','',t); assert n==4,n
put('''        *(dataclasses.replace(device, removal_smooth_px=sigma) for sigma in (0.0, 0.4)),
''','')
put('''        removal_smooth_px=None,
''','')
put('''    assert len(table) == len(presets.FORMS) == 20 and''','''    assert len(table) == len(presets.FORMS) == 19 and''')
put('''    assert read["removal_smooth_px"] == device.removal_smooth_px == 0.3
''','')
p.write_text(t)
p=pathlib.Path(W+"tests/test_octa_dataset.py"); t=p.read_text()
put("Where one of the last eleven forms is off, its numbers have no entry.","Where one of the last ten forms is off, its numbers have no entry.")
put("    assert len(presets.FORMS) == 20\n","    assert len(presets.FORMS) == 19\n")
put("len(presets.OFF_BY_DEFAULT) == 13\n","len(presets.OFF_BY_DEFAULT) == 12\n")
put("    # the eleven forms that are off unless a preset has them, with the numbers of the one\n","    # the ten forms that are off unless a preset has them, with the numbers of the one\n")
put('"Eleven more forms are rules','"Ten more forms are rules',2)
put("of_the_eleven","of_the_ten",3)
put("# The eleven forms that are off unless a preset has them, as a params file turns them on","# The ten forms that are off unless a preset has them, as a params file turns them on")
put("ELEVEN_FORMS","TEN_FORMS",4)
put('''    "removal_smooth_px": 0.3,
''','')
put("turn_the_eleven_forms_of","turn_the_ten_forms_of")
put("turn all eleven forms on","turn all ten forms on")
put('''            removal_smooth_px=0.3,
''','')
put('''            "removal_smooth_px",
''','')
put('''"`removal_grey`, `removal_near`, `removal_noise`, `removal_smooth_px`, "
''','''"`removal_grey`, `removal_near`, `removal_noise`, "
''')
put("Seven of the eleven forms act on","Six of the ten forms act on")
put('''        *("removal_smooth_px", "removal_background", "foot_grey"),
''','''        *("removal_background", "foot_grey"),
''')
put("all_seven","all_six",2)
put("        # code of before the eleven forms that are off by default\n","        # code of before the ten forms that are off by default\n")
put('''            "`forms.removal_noise`, `forms.removal_smooth_px`, "
''','''            "`forms.removal_noise`, "
''')
put('''    if device.removal_smooth_px is not None:
        said.append((1.0, f"`removal_smooth_px` = {device.removal_smooth_px:g}"))
''','')
put("The numbers of the eleven forms that are off","The numbers of the ten forms that are off")
put("has one of the eleven\n","has one of the ten\n")
put('''        "projections may lose `removal_background` in the place of the local one). The labels "
''','''        "projections may lose `removal_background` in the place of the last two). The labels "
''')
p.write_text(t)
p=pathlib.Path(W+"docs/model.md"); t=p.read_text()
put('''**Eleven more forms are off unless a preset has them.** Each is a field with a default at which its
rule is off, and only `plex_3mm_matched` has them on, all eleven:
''','''**Ten more forms are off unless a preset has them.** Each is a field with a default at which its
rule is off, and only `plex_3mm_matched` has them on, all ten:
''')
put('''| the blur of such a slab | `removal_smooth_px`, a sigma in pixels | none | such a slab is smoothed with that sigma in the place of `smooth_px` |
''','')
put('''in the place of the local background that the display takes from every other slab |''','''in the place of the backgrounds that the display takes from every slab |''')
put('''which the device removes projections loses that share of its mean under a Gaussian of that sigma
once they are removed, in the place of the `local_background` of the display. The wide background
it loses as every slab does, and the level at which the backgrounds hold the picture,
`background_most`, is that of the display. The picture before the removal is shown as every other
slab is.
''','''which the device removes projections loses that share of its mean under a Gaussian of that sigma
once they are removed, and neither the `local_background` nor the `background_wide` of the
display. The level at which the backgrounds hold the picture, `background_most`, is that of the
display. The picture before the removal is shown as every other slab is.
''')
a=t.index("**The blur of such a slab.** Every slab is smoothed"); b=t.index("**What the removal leaves grey** (`compose.grey_of_removal`)."); t=t[:a]+t[b:]
put('''well; none of these is in e (below). With `removal_smooth_px` the expected value of such a slab is
smoothed with that sigma. The level theta''','''well; none of these is in e (below). The level theta''')
put("chain was found with its eleven forms.","chain was found with its ten forms.")
put('''and a `foot_grey` with a level and no reach, a
`removal_smooth_px` and a `width_px` of more than 256 pixels and a `drift_even` of more than 256
B-scans, each of them
below 0, and `looks`''','''and a `foot_grey` with a level and no reach, a
`width_px` of more than 256 pixels and a `drift_even` of more than 256 B-scans, either of them
below 0, and `looks`''')
put("without the eleven forms with a default where","without the ten forms with a default where")
put("Of the eleven forms that are off unless a preset has them (13.3) it says","Of the ten forms that are off unless a preset has them (13.3) it says")
put("but those of the eleven forms that are off in it:","but those of the ten forms that are off in it:")
put("| Eleven more rules as forms that are off |","| Ten more rules as forms that are off |")
put("what the removal does to the noise, the blur and the background of such a slab,","what the removal does to the noise, the background of such a slab,")
put("the first seven on four pairs of pictures","the first six on four pairs of pictures")
put("where it shows vessels of its own, has a blur and loses a background of its own,","where it shows vessels of its own, loses a background of its own,")
put('''Each is a frozen record of 40 fields: 32 in the order of
the chain, and last eight forms that are off unless a preset has them, the gaps of thin vessels and
seven of a slab''','''Each is a frozen record of 39 fields: 32 in the order of
the chain, and last seven forms that are off unless a preset has them, the gaps of thin vessels and
six of a slab''')
put("these eleven and those above: where a preset holds each","these ten and those above: where a preset holds each")
p.write_text(t)
print("done")
