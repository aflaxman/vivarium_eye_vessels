import re
src=open("/dev/shm/look2/evidence_port.py").read()
i=src.index("# beside the search"); src=src[:i]
src=src.replace('open(F,"w").write(t)','')
exec(src)
ch('''        "Pictures of nine eyes of the model with a loss and without a grey go the other way: "
        "0.27, 0.30, 0.29, 0.27 and 0.18, and black from 0.21 to 0.25. Without a grey the "
        "search came less near to the published numbers. What in the device leaves a grey "
        "there has not been measured. "
''','''        "Pictures of nine eyes of the model with a loss and without a grey go the other way: "
        "0.27, 0.30, 0.29, 0.27 and 0.18, and black from 0.21 to 0.25. Without a grey a "
        "search came less near to the published numbers. What in the device leaves a grey "
        "there has not been measured. The last search returned 0.28 V with no veil beside it. "
        "Readers, AI vision models, put pictures with 0.1 V before those with 0.28 V in eight "
        "of twelve orders, and those with a veil as well before both (removal_veil). "
''')
ch('''        "the 20th, 40th, 60th, 80th and 95th percentile, and 0.57 of the fine structure that "
''','''        "the 20th, 40th, 60th, 80th and 95th percentile, and 0.57 of the fine structure that "
''')
ch('''    "gaps.soft": _HELD_IN_THE_SEARCH,
''','''    "gaps.soft": _HELD_IN_THE_SEARCH,
    "removal_background": (
        "The share of its mean under a Gaussian that the deep slab loses once the projections "
        "are removed, and the sigma of that, um, in the place of the two backgrounds that the "
        "display takes from every slab. With those the search did not come near to the grain "
        "of the dark centre and to the ground between the vessels at once. That a device "
        "treats its slabs differently is assumed. "
    ),
''')
a=t.index('    "slabs.superficial.bottom": (\n        "E: start value.'); b=t.index('    "noise.0.bottom": (\n',a)
t=t[:a]+'''    "slabs.superficial.bottom": (
        "E: start value. The superficial slab ends a little below the border of the inner "
        "plexiform and the inner nuclear layer, by an offset at which it holds all of the "
        "superficial bed of an eye with side trees and the upper part of the intermediate one "
        "(docs/model.md, section 13.10, has how much it holds with other offsets). "
        "By the published rule of the device (ZEISS_IPL), by which plex_3mm cuts, it would "
        "end far below that border in the layer model of this package, with the "
        "intermediate bed and, beside the dark centre, the deep one in it. Closed dark cells "
        "beside the edge of the dark centre, a mm of that edge, in the three strips of 0.1 mm "
        "outside it: 5.9, 7.8 and 10.7 in four of the published pictures of the superficial "
        "slab, 11.8, 16.7 and 18.2 in nine eyes with side trees cut by that rule, and 8.6, "
        "9.9 and 8.8 in two such eyes with the superficial bed alone. So a cut near that "
        "border is what the published pictures ask for under the layer model of this package, "
        "and no finding on the software of the device. Whether the model has its layers too "
        "thin or the device cuts otherwise than by the published rule is not known. "
        + _by_readers(
            "superficial",
            "where the slab ends",
            "2 um below that border came before 18 um above it, where this preset had ended "
            "it, in eleven of twelve orders in each of two rounds, before 8 um above it in "
            "eleven of twelve and before 12 um below it in seven of twelve",
        )
    ),
    "slabs.deep.top": (
        "E: start value. The deep slab begins above the published rule of the device "
        "(ZEISS_IPL), by an offset at which it holds nearly all of the intermediate bed "
        "farther than 0.8 mm from the fovea. A search had returned 29.9 um. With that the "
        "slab held more of the intermediate bed the farther from the fovea, and its picture "
        "grew brighter towards the corners: the mean grey at 1.5 to 1.75 mm from the fovea, "
        "over that at 0.9 to 1.2 mm, is 0.87 to 1.12 in the four published pictures of the "
        "deep slab, 1.12 to 1.22 in three eyes of the model cut 29.9 um above that rule and "
        "1.05 to 1.16 with 45 um. "
        + _by_readers(
            "deep",
            "where the slab begins",
            "45 um above the rule, with an intermediate bed of 0.9 of the lumen, came before "
            "29.9 um in eight of twelve orders",
        )
        + " The gain, the noise and the removal of this slab are those that were found with "
        "29.9 um. At the border of the inner plexiform and the inner nuclear layer itself, in "
        "an earlier trial with an intermediate bed of full lumen, that bed crossed the deep "
        "one in the picture and hid its small trees."
    ),
'''+t[b:]
ch('''    for of_its_own in (_OF_THE_DRIFT, _OF_THE_CUT):
        if place in of_its_own:
''','''    for of_its_own in (_OF_THE_DRIFT, _OF_THE_CUT, _OF_THE_SPECKLE, _OF_THE_VEIL):
        if place in of_its_own:
''')
ch('''    """Where a number of ``plex_3mm_matched`` comes from: from one of the two searches, from
    what was counted for the cut of its superficial slab, from the rows of the pictures, or
    from the preset that it was made from, whose entry it then has with the words that say
    so."""
''','''    """Where a number of ``plex_3mm_matched`` comes from: from one of the two searches, from
    readers, from the rows of the pictures, or from the preset that it was made from, whose
    entry it then has with the words that say so."""
''')
# what is not claimed
ch('''        "that its slabs are the published ones of its device: the superficial slab ends by "
        "a border of the layers, far above the place that the published rule gives it in "
        "the layer model of this package, because that is what the published pictures ask "
        "for under that model. Whether the model has its layers too thin or the device cuts "
        "otherwise is not known.",
''','''        "that its slabs are the published ones of its device: the superficial slab ends by "
        "a border of the layers, far above the place that the published rule gives it in "
        "the layer model of this package, and the deep one begins above that place, because "
        "that is what the published pictures ask for under that model. Whether the model has "
        "its layers too thin or the device cuts otherwise is not known.",
''')
ch('''was found with the six forms that this preset "
''','''was found with the eight forms that this preset "
''')
open(F,"w").write(t)
