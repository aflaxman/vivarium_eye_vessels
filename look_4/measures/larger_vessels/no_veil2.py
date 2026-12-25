F="src/vivarium_eye_vessels/octa/presets.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:140]); t=t.replace(a,b)
def cut(a,b,new=""):
    global t
    assert t.count(a)==1,(t.count(a),a[:120]); i=t.index(a); j=t.index(b,i+1); t=t[:i]+new+t[j:]
ch("were matched to published pictures and with eight forms that","were matched to published pictures and with seven forms that")
ch("Eight more forms are fields with a default at which their rule is off. No preset holds\none of them but ``plex_3mm_matched``, which has all eight on:","Seven more forms are fields with a default at which their rule is off. No preset holds\none of them but ``plex_3mm_matched``, which has all seven on:")
cut("- ``removal_veil``, a level in V, with ``removal_veil_power`` and the length\n","- ``removal_background``, a share and a length in um: the local background that a slab\n")
ch("``plex_3mm`` with some of its numbers set anew and with the eight forms above.","``plex_3mm`` with some of its numbers set anew and with the seven forms above.")
ch('    "removal_veil_um",\n    "removal_background",\n','    "removal_background",\n')
ch('    "removal_veil": (0.0, 1.0),\n',''); ch('    "removal_veil_power",\n)',')')
ch("    Five forms stand last, each off","    Four forms stand last, each off")
cut("``removal_veil`` is the level, in V, of a second grey, which goes by a\n","``removal_background`` is a share and a sigma\n","A loss and a grey\n    outside 0 to 1 and a power that is not above 0 are refused; a power beside a 0 is\n    not read. ")
ch('''    removal_veil: float = 0.0
    removal_veil_power: float = 1.0
    removal_veil_um: float = 0.0
''','')
cut('    "removal_veil": Form(\n','    "removal_background": Form(\n')
ch('''    without its projections, for the length of the veil that lies on one and for the step of
    a drift, and a number of the other forms that lies outside its range (``_RANGES``,
    ``_ABOVE_0``).
''','''    without its projections and for the step of a drift, and a number of the other forms
    that lies outside its range (``_RANGES``, ``_ABOVE_0``).
''')
ch('''slab, the likeness of the speckle of neighbouring A-scans, the level of the grey that the
# removal leaves and all of the veil), and for the drift of the eye.''','''slab, the likeness of the speckle of neighbouring A-scans, the noise of the inner zone, what
# the removal takes from the deep slab and how much of a grey it leaves), and for the drift
# of the eye.''')
ch('''    "removal_loss": 0.893,
    "removal_loss_power": 2.2,
''','''    "removal_loss": 0.5,
    "removal_loss_power": 1.0,
''')
ch('''    "removal_veil": 0.25,
    "removal_veil_power": 10.0,
    "removal_veil_um": 35.0,
''','')
cut("# The veil, of which no number was looked for by a search.\n","# The static noise of the inner zone, which readers chose once the superficial slab ended\n")
# what the removal takes and leaves: chosen by readers behind what was read on the pairs
ch('''        "under a vessel that is less bright than a wide one. With a loss in proportion the "
        "search came less near to the published numbers. "
''','''        "under a vessel that is less bright than a wide one. The search had returned 2.2, "
        "beside a loss of 0.893: with these the 97th percentile, at the seven steps that the "
        "entry of the loss names, falls at the last step alone. "
''')
ch('''        "there has not been measured. The last search returned 0.28 V with no veil beside it. "
        "Readers, AI vision models, put pictures with 0.1 V before those with 0.28 V in eight "
        "of twelve orders, and those with a veil as well before both (removal_veil). "
''','''        "there has not been measured. The search had returned 0.28 V. "
''')
ch('''# What is to be said of a number of the table beside its search.
''','''# What readers chose of these: how much of itself the deep slab loses and how much of a grey
# is left there.
_UNDER_WIDE_VESSELS = _by_readers(
    "deep",
    "what the removal of projections takes from the slab and what it leaves there",
    "in the last of three rounds, on whole pictures of three eyes that have wide vessels in "
    "the field, these three numbers came first in nine of twelve, before a loss of 0.4 with "
    "a grey of 0.05 V in eleven, and before three versions with a second, soft grey along the "
    "widest vessels, which the package does not have, in ten, twelve and twelve. In the two "
    "rounds before it less loss and less of that second grey had come first each time: the "
    "loss of the search, 0.893 by the power 2.2, was last but one or last in twelve of "
    "twelve, and one of 0.8 by that power, which had come before it, last in twelve of twelve "
    "behind losses of 0.5 to 0.65. With a great loss a wide vessel leaves an empty lane or a "
    "smooth band in the deep picture, and in the published ones the vessels cross it. Where "
    "the superficial picture shows the inside of a wide vessel (above 0.62 of its 99.5th "
    "percentile under a Gaussian of 15 um) the deep one has 0.16, 0.68, 1.42 and 2.21 times "
    "its mean at the 20th, 50th, 80th and 95th percentile in the mean of four published "
    "pairs, 0.20, 0.69, 1.44 and 2.34 in that of nine eyes of the model with these numbers, "
    "and 0.63 and 0.65 of the fine structure that it has elsewhere",
)
_CHOSEN_OF_THE_REMOVAL = {
    place: f"E: start value. {_ON_THE_PAIRS[place]}{_UNDER_WIDE_VESSELS}"
    for place in ("removal_loss", "removal_loss_power", "removal_grey")
}
# What is to be said of a number of the table beside its search.
''')
ch('''_BESIDE_THE_SEARCH = {
    **_ON_THE_PAIRS,
''','''_BESIDE_THE_SEARCH = {
    "removal_grey_power": _ON_THE_PAIRS["removal_grey_power"],
''')
ch('''    chosen = (_OF_THE_SPECKLE, _OF_THE_VEIL, _OF_THE_GRAIN)
''','''    chosen = (_OF_THE_SPECKLE, _OF_THE_GRAIN, _CHOSEN_OF_THE_REMOVAL)
''')
ch('''        "of what its pictures do not show, was found with the eight forms that this preset "
''','''        "of what its pictures do not show, was found with the seven forms that this preset "
''')
ch('''set numbers of the two deeper beds, those of the deep slab (its gain, the outer noise zone,
what the removal of projections takes from it, the background that it loses) and the looks
that an A-scan sees. Readers, AI vision models, chose the rest in rounds in which they put
versions of the same eyes in the order of their likeness to the published pictures: where
the two slabs are cut, how alike the speckle of neighbouring A-scans is, the noise of the
inner zone, the greys that the removal leaves, and more of the numbers of the beds.''','''set numbers of the two deeper beds, those of the deep slab (its gain, the outer noise zone,
how much of a tail the removal of projections leaves, the background that it loses) and the
looks that an A-scan sees. Readers, AI vision models, chose the rest in rounds in which they
put versions of the same eyes in the order of their likeness to the published pictures:
where the two slabs are cut, how alike the speckle of neighbouring A-scans is, the noise of
the inner zone, how much of itself the deep slab loses with the projections and how much of a
grey is left there, and more of the numbers of the beds.''')
open(F,"w").write(t)
