F="src/vivarium_eye_vessels/octa/presets.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
# the head of the module
ch('''numbers were looked for outside this package, by searches over the settings of capillary
beds and of a camera together: one on five published pictures of the superficial slab of
the device, and one on four of its deep slab, all from the same five articles. The second
set numbers of the two deeper beds and of the crowns, those of the deep slab (its gain, the
outer noise zone, all of what the removal of projections does to it) and the looks that an
A-scan sees; readers, AI vision models, chose the top of the deep slab after it, and more
of the numbers of the beds. The beds are those that this package builds with side trees. So
''','''numbers were looked for outside this package, by searches over the settings of capillary
beds and of a camera together: one on five published pictures of the superficial slab of
the device, and one on four of its deep slab, all from the same five articles. The second
set numbers of the two deeper beds, those of the deep slab (its gain, the outer noise zone,
what the removal of projections takes from it, the background that it loses) and the looks
that an A-scan sees. Readers, AI vision models, chose the rest in rounds in which they put
versions of the same eyes in the order of their likeness to the published pictures: where
the two slabs are cut, how alike the speckle of neighbouring A-scans is, the two greys that
the removal leaves, and more of the numbers of the beds. The beds are those that this
package builds with side trees. So
''')
ch('''superficial one ends. In ``plex_3mm_matched`` it does not. Its superficial slab ends by a
border of the layers, so far above ``IPL_INL`` that next to nothing of the intermediate
bed is in it, and its inner noise zone ends there as well. Its deep slab begins beside the
published rule of the device, a little above ``ZEISS_IPL``, and with it its outer noise
zone. At the fovea that lies deeper in the layer model of this package: the tissue between
is in neither slab, with about half of the intermediate bed, and in neither zone. On and about
the nerve head it lies less deep, because ``IPL_INL`` goes down with the whole of the thick
nerve fibre layer there and ``ZEISS_IPL`` with 0.7 of it: the two slabs overlap, both show
what lies in both, and so do the two zones. ``docs/model.md``, section 13.10, has how much
lies between them and how far they overlap.''','''superficial one ends. In ``plex_3mm_matched`` it does not. Its superficial slab ends by a
border of the layers, a little below ``IPL_INL``, so that some of the intermediate bed
shows dimly in it, and its inner noise zone ends there as well. Its deep slab begins above
the published rule of the device, 45 um above ``ZEISS_IPL``, so that it holds the
intermediate bed @@SHARE@@, and with it its outer noise zone. @@BETWEEN@@ ``docs/model.md``, section 13.10, has how much
lies between them and how far they overlap.''')
# the table's comment
ch('''# every other number of it is that of plex_3mm. They are numbers of the two searches that
# the entries below name, to three digits, but for those that no search looked for (the soft
# edge of the gaps and the offsets of rows), for the cut of the superficial slab, for the
# top of the deep one, which readers chose, and for the drift of the eye. Two of its places
''','''# every other number of it is that of plex_3mm. They are numbers of the two searches that
# the entries below name, to three digits, but for those that no search looked for (the soft
# edge of the gaps and the offsets of rows), for those that readers chose (the cut of either
# slab, the likeness of the speckle of neighbouring A-scans, the level of the grey that the
# removal leaves and all of the veil), and for the drift of the eye. Two of its places
''')
ch('''    f"deep slab. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. Statistic: the greys, the grain of "
    "the dark centre, the lines and the small trees, the patches of 0.06 to 0.24 mm, and "
    "what the deep picture shows where the superficial one is bright, of four published "
    "pairs of pictures of PLEX Elite 9000 at 3 x 3 mm, the superficial and the deep one of "
    "one scan each, from these articles but that of Kawai et al."
)
''','''    f"deep slab. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. Statistic: some 250 numbers of the "
    "greys, of the texture between 0.026 and 0.16 mm, of the grain of the dark centre and "
    "its directions, of the brightness and the lines by their distance from the rim of that "
    "centre and of the ground between the vessels, also against the superficial picture, of "
    "four published pairs of pictures of PLEX Elite 9000 at 3 x 3 mm, the superficial and "
    "the deep one of one scan each, from these articles but that of Kawai et al."
)
# What readers did who chose a number: the words before and behind what they were shown.
_READERS = (
    "Experiment: four AI vision models put versions of the {slab} picture of each of three "
    "eyes of the model, which differ in {what}, in the order of their likeness to published "
    f"pictures of that slab, made outside this package. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. "
    "Statistic: {found}."
)


def _by_readers(slab: str, what: str, found: str) -> str:
    """The end of an entry of a number that readers chose: what they put in order, beside
    which pictures, and what they put before what."""
    return _READERS.format(slab=slab, what=what, found=found)


''')
ch('''_OF_THE_DEEP_SEARCH = ("looks_max", "removal_", "slabs.deep.", "noise.1.")
''','''_OF_THE_DEEP_SEARCH = ("looks_max", "removal_", "slabs.deep.", "noise.1.")
# The numbers of the speckle that readers chose. The two were found apart: along a row the
# speckle was much more alike than across the rows.
_ALIKE = _by_readers(
    "superficial",
    "how alike the speckle of neighbouring A-scans is, along the rows and across them",
    "0.7 for both came before the numbers of the search, 0.857 and 0.511, in ten of twelve "
    "orders and, in a second round, in nine of twelve. What asked for it was counted on deep "
    "pictures: stretches of 0.06 mm that are brighter than 2.2 times the mean of the picture, "
    "a mm^2, are 1.31 times as many along the rows as in the other directions in four "
    "published pictures, 1.7 times with the numbers of the search and 1.38 with 0.6 for both",
)
_OF_THE_SPECKLE = {
    "speckle_corr": (
        "E: start value. How alike the speckle of neighbouring A-scans of a row is, set anew "
        "together with the constant by which it is alike across the rows (overlap_b), so "
        f"that a picture has fewer bright bars along its rows. {_ALIKE}"
    ),
    "overlap_b": (
        "E: start value. The constant of the overlap law, by which the speckle of "
        "neighbouring rows is alike, set anew together with its likeness along a row "
        f"(speckle_corr), so that a picture has fewer bright bars along its rows. {_ALIKE}"
    ),
}
# The veil, of which no number was looked for by a search.
_OF_THE_VEIL = {
    place: (
        f"E: start value. {words} "
        + _by_readers(
            "deep",
            "the greys that the removal of projections leaves",
            "with this veil and a sharp grey of 0.1 V before that grey alone in eight of "
            "twelve orders in each of two rounds, and before the veil alone in ten of "
            "twelve, of which they said that it lay as a smooth band without vessels. A veil "
            "of 70 um came no better, and no other power was tried",
        )
    )
    for place, words in {
        "removal_veil": (
            "The level, in V, of a soft second grey about the widest vessels above the deep "
            "slab, laid on once that slab has lost its background. What asks for it is that "
            "the ground between the vessels of the published pictures differs from place to "
            "place by 0.12 of the mean grey, and by 0.09 in pictures of the model without a "
            "veil and with an intermediate bed that is alike everywhere."
        ),
        "removal_veil_power": (
            "The power with which that veil goes by the brightness of the vessel above: with "
            "a great one it lies about the widest vessels alone."
        ),
        "removal_veil_um": (
            "The sigma, um, of the Gaussian by which that veil is spread."
        ),
    }.items()
}
''')
# beside the search
ch('''        "Pictures of nine eyes of the model with a loss and without a grey go the other way: "
        "0.27, 0.30, 0.29, 0.27 and 0.18, and black from 0.21 to 0.25. Without a grey the "
        "search came less near to the published numbers. What in the device leaves a grey "
        "there has not been measured. "
''','''        "Pictures of nine eyes of the model with a loss and without a grey go the other way: "
        "0.27, 0.30, 0.29, 0.27 and 0.18, and black from 0.21 to 0.25. Without a grey a "
        "search came less near to the published numbers. What in the device leaves a grey "
        "there has not been measured. The last search returned 0.28 V for it with no veil "
        "beside it; readers, AI vision models, put pictures with 0.1 V before those with "
        "that in eight of twelve orders, and with a veil as well before both "
        "(removal_veil). "
''')
ch('''        f"noise.{number}.scale_per_um": (
            f"With it above 0 the noise''','''        "removal_background": (
            "The share of its mean under a Gaussian, and the sigma of that, um, that the deep "
            "slab loses once the projections are removed, in the place of the two backgrounds "
            "that the display takes from every slab: with those the search came less near to "
            "the grain of the dark centre and to the ground between the vessels at once. That "
            "a device treats its slabs differently is assumed. "
        ),
        **{
        f"noise.{number}.scale_per_um": (
            f"With it above 0 the noise''') if False else None
open(F,"w").write(t)
