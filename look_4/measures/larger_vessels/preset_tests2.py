F="tests/test_octa_presets.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
ch('"noise.0.scale": 0.0271','"noise.0.scale": 0.004'); ch('"noise.0.offset": 0.0345','"noise.0.offset": 0.042'); ch('"noise.0.scale_per_um": 0.0328','"noise.0.scale_per_um": 0.19')
ch('''OF_THE_SPECKLE = ("overlap_b", "speckle_corr")
''','''OF_THE_SPECKLE = ("overlap_b", "speckle_corr")
OF_THE_GRAIN = ("noise.0.scale", "noise.0.offset", "noise.0.scale_per_um")
''')
ch('''# numbers that readers chose, the veil, the likeness of the speckle, the cut at which the
# superficial slab ends and that at which the deep one begins; the bounds of the noise zones,
# which follow from the two slabs; and the three numbers of the drift. Every other one is a
# number of the search on pictures of the superficial slab.
''','''# numbers that readers chose, the veil, the likeness of the speckle, the noise of the inner
# zone, the cut at which the superficial slab ends and that at which the deep one begins; the
# bounds of the noise zones, which follow from the two slabs; and the three numbers of the
# drift. Every other one is a number of the search on pictures of the superficial slab.
''')
ch('''    and place not in (*OF_THE_VEIL, *OF_THE_SPECKLE)
''','''    and place not in (*OF_THE_VEIL, *OF_THE_SPECKLE, *OF_THE_GRAIN)
''')
ch('''            {"gaps.soft", "noise.0.scale_per_um", offsets},
''','''            {"gaps.soft", offsets},
''')
ch('''        **dict.fromkeys(
            OF_THE_VEIL,
''','''        **dict.fromkeys(
            OF_THE_GRAIN,
            (
                "superficial",
                "the static noise, as squares of 1.5 mm about the dark centre",
                ["eleven"],
            ),
        ),
        **dict.fromkeys(
            OF_THE_VEIL,
''')
ch('''    for of_a_kind in (OF_THE_SPECKLE, OF_THE_VEIL):
''','''    for of_a_kind in (OF_THE_SPECKLE, OF_THE_VEIL, OF_THE_GRAIN):
''')
ch('''    cut of the superficial one, the likeness of the speckle and the veil are of readers, AI
    vision models, who put versions of the model in order, and their entries say what they put
    before what.''','''    cut of the superficial one, the likeness of the speckle, the noise of the inner zone and
    the veil are of readers, AI vision models, who put versions of the model in order, and
    their entries say what they put before what.''')
open(F,"w").write(t)
