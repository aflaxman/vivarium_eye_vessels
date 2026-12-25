F="src/vivarium_eye_vessels/octa/presets.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
ch('    "noise.0.scale": 0.0271,\n    "noise.0.offset": 0.0345,\n','    "noise.0.scale": 0.004,\n    "noise.0.offset": 0.042,\n')
ch('    "noise.0.scale_per_um": 0.0328,\n','    "noise.0.scale_per_um": 0.19,\n')
ch('''# What was read on the pairs before what the removal of projections takes from a deep slab
''','''# The static noise of the inner zone, which readers chose once the superficial slab ended
# deeper than it did in the search.
_GRAINS = (
    "What asks for it was counted on the dark centre of superficial pictures: the spread of "
    "its greys over the mean grey of the tissue is 0.147 to 0.169 in four published pictures, "
    "0.193 to 0.264 in nine eyes of the model with the noise of the search, whose slab had "
    "ended 20 um less deep and was so much thinner there, and 0.147 in the mean of the same "
    "eyes with this noise (0.096 to 0.244). "
    + _by_readers(
        "superficial",
        "the static noise, as squares of 1.5 mm about the dark centre",
        "this noise came first in 23 of 24 orders of two rounds, before the noise of the search "
        "with either cut and before six others that were stronger, among them one that is alike "
        "at every thickness, or weaker. Of those that were tried the grain came the later the "
        "stronger it was, but for the weakest, which came behind this one in eleven of twelve",
    )
)
_OF_THE_GRAIN = {
    "noise.0.scale": (
        "E: start value. The scale of the static noise of the inner zone, in V, where a slab "
        f"holds next to nothing of the zone. {_GRAINS}"
    ),
    "noise.0.offset": (
        f"E: start value. The offset of the static noise of the inner zone, in V. {_GRAINS}"
    ),
    "noise.0.scale_per_um": (
        "E: start value. With it above 0 the noise of the inner zone grows with the tissue of "
        "the zone that a slab holds; 0 is one scale at every thickness. That is an option of "
        f"the record, and no law of the instrument. {_GRAINS}"
    ),
}
# What was read on the pairs before what the removal of projections takes from a deep slab
''')
ch('''    **{
        f"noise.{number}.scale_per_um": (
            f"With it above 0 the noise of the {zone} zone grows with the tissue of the zone "
            "that a slab holds; 0 is one scale at every thickness. That is an option of the "
            "record, and no law of the instrument. "
        )
        for number, zone in enumerate(("inner", "outer"))
    },
''','''    "noise.1.scale_per_um": (
        "With it above 0 the noise of the outer zone grows with the tissue of the zone that a "
        "slab holds; 0 is one scale at every thickness. That is an option of the record, and "
        "no law of the instrument. "
    ),
''')
ch('''    for of_its_own in (_OF_THE_DRIFT, _OF_THE_CUT, _OF_THE_SPECKLE, _OF_THE_VEIL):
''','''    chosen = (_OF_THE_SPECKLE, _OF_THE_VEIL, _OF_THE_GRAIN)
    for of_its_own in (_OF_THE_DRIFT, _OF_THE_CUT, *chosen):
''')
ch('''the two slabs are cut, how alike the speckle of neighbouring A-scans is, the two greys that
the removal leaves, and more of the numbers of the beds.''','''the two slabs are cut, how alike the speckle of neighbouring A-scans is, the noise of the
inner zone, the greys that the removal leaves, and more of the numbers of the beds.''')
ch('''        "superficial bed of an eye with side trees and the upper part of the intermediate one "
''','''        "superficial bed of an eye with side trees and more than half of the intermediate one "
''')
open(F,"w").write(t)
