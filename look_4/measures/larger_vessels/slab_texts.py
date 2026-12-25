import re
F="src/vivarium_eye_vessels/octa/presets.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
a=t.index("**Two slabs without one border.**"); b=t.index("**What a preset brings to the randomiser.**",a)
t=t[:a]+'''**Two slabs without one border.** In the six other presets the deep slab begins where the
superficial one ends. In ``plex_3mm_matched`` it does not. Its superficial slab ends by a
border of the layers, a little below ``IPL_INL``, so that it holds more than half of the
length of the intermediate bed beside the superficial one, and its inner noise zone ends
there as well. Its deep slab begins above the published rule of the device, 45 um above
``ZEISS_IPL``, and with it its outer noise zone, so that it holds nearly all of the
intermediate bed beside the deep one. Within about 0.8 mm of the fovea tissue lies between
the two that neither shows; farther out they overlap, and both show about half of the
intermediate bed. ``docs/model.md``, section 13.10, has how much of each bed either holds.
``all`` and ``retina`` are cut as those of ``plex_3mm`` are and hold it all; tissue that is in
neither zone brings them no noise of its own.

'''+t[b:]
a=t.index('''        "that its two single slabs together show every vessel, or that a vessel is in one "
'''); b=t.index('''        (_MATCHED,),
''',a)
t=t[:a]+'''        "that its two single slabs show different vessels, or together every vessel. In "
        "fields of 3 mm at the fovea of eleven eyes with side trees 51 to 56 % of the length "
        "of the intermediate bed is in both slabs, 61 to 63 % in the superficial one and 88 "
        "to 93 % in the deep one, and 0 to 2 % in neither; the deep bed is in the deep one "
        "alone. The two overlap over 92 to 94 % of the area within 3 mm of the fovea, by up to "
        "45 um, and over 100 % of a field of 3 mm about the nerve head, by up to 176 um, and "
        "both show what lies in both (docs/model.md, section 13.10). The slabs all and retina "
        "hold all beds.",
'''+t[b:]
ch('''(ZEISS_IPL), by an offset at which it holds nearly all of the intermediate bed "''','''(ZEISS_IPL), by an offset at which it holds nearly all of the intermediate bed "''')
open(F,"w").write(t)
