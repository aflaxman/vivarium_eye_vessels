"""ten forms -> twelve: documents, docstrings (run once, from the tree)"""
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("docs/model.md",[
("**Ten more forms are off unless a preset has them.** Each is a field with a default at which its\nrule is off, and only `plex_3mm_matched` has them on, all ten:",
 "**Twelve more forms are off unless a preset has them.** Each is a field with a default at which its\nrule is off, and only `plex_3mm_matched` has them on, all twelve:"),
("| Form | Field | Off | What it does where it is on |\n|---|---|---|---|\n| what a slab loses",
 "| Form | Field | Off | What it does where it is on |\n|---|---|---|---|\n"
 "| the clusters of the noise | `clusters` of a noise zone, a share and a length in um | 0 and 0 | that share of the variance of the field from which the static noise of the zone is drawn belongs to a part that is smooth over that length (the sigma of a Gaussian): the noise at one place keeps its law, and the grain comes in clusters |\n"
 "| a noise that is fainter where the zone holds more tissue | `thin_power` of a noise zone, a power | 0 | the static noise of the zone is multiplied by the tissue that the zone holds there, in units of 100 um, to the power of minus this |\n"
 "| what a slab loses"),
("in the place of the backgrounds that the display takes from every slab |","in the place of the `local_background` that the display takes from every slab |"),
("these ten and those above:","these twelve and those above:"),
("but those of the ten forms that are off in it: 80 for an AngioVue or a Triton preset, 84 for\n`plex_3mm` and for `plex_6mm` and 100 for `plex_3mm_matched`, 588 in all.",
 "but those of the twelve forms that are off in it: 80 for an AngioVue or a Triton preset, 84 for\n`plex_3mm` and for `plex_6mm` and 103 for `plex_3mm_matched`, 591 in all."),
("14, 8, 18, 11 and 33. Of the 40 numbers that `plex_3mm_matched` does not carry from `plex_3mm`, 31\nare start values of the four searches: 10 of the one over vessels and camera on superficial\npictures, which held `gaps.soft` and the offsets of rows where they are, one of that on deep\npictures, 7 of the one over the noise and the display of the superficial slab and 13 of the one over\nthe camera of the deep slab.",
 "14, 8, 18, 11 and 33. Of the 45 numbers that `plex_3mm_matched` does not carry from `plex_3mm`, 36\nare start values of the four searches: 9 of the one over vessels and camera on superficial\npictures, which held `gaps.soft` and the offsets of rows where they are, one of that on deep\npictures, 12 of the one over the noise and the display of the superficial slab and 14 of the one over\nthe camera of the deep slab."),
("was read on the rows of the superficial pictures and two are assumed; of the 100 of\n`plex_3mm_matched`, 12, 8, 7, 40 and 33.",
 "was read on the rows of the superficial pictures and two are assumed; of the 103 of\n`plex_3mm_matched`, 12, 8, 7, 44 and 32."),
("chain was found with its ten forms. Whatever hands","chain was found with its twelve forms. Whatever hands"),
("SHA-256 of all fields of a preset, forms and numbers, without the ten forms with a default where","SHA-256 of all fields of a preset, forms and numbers, without the twelve forms with a default where"),
("takes a share of a local mean from every slab (below). With a `removal_background` a slab from\nwhich the device removes projections loses that share of its mean under a Gaussian of that sigma\nonce they are removed, and neither the `local_background` nor the `background_wide` of the\ndisplay. The level",
 "takes a share of a local mean from every slab (below). With a `removal_background` a slab from\nwhich the device removes projections loses that share of its mean under a Gaussian of that sigma\nonce they are removed, in the place of the `local_background` of the display; the\n`background_wide` it loses as every slab does. The level"),
("replaced in the same way. Of the ten forms that are off unless a preset has them (13.3) it says","replaced in the same way. Of the twelve forms that are off unless a preset has them (13.3) it says"),
("| Ten more rules as forms that are off | what a slab loses to the removal of projections,","| Twelve more rules as forms that are off | a static noise that comes in clusters, one that is fainter where its zone holds more tissue, what a slab loses to the removal of projections,"),
("on numbers of published pictures of one device: the first six on four pairs of pictures, the superficial and the deep one of a scan each, and the others on five superficial pictures","on numbers of published pictures of one device: the clusters and the six rules of the removal on four pairs of pictures, the superficial and the deep one of a scan each, and the others on five superficial pictures"),
])
edit("src/vivarium_eye_vessels/octa/__init__.py",[
("is changed alone. Ten more forms are off unless a preset has them, and only\n  ``plex_3mm_matched`` has: a share of its flow","is changed alone. Twelve more forms are off unless a preset has them, and only\n  ``plex_3mm_matched`` has: a static noise that comes in clusters (``clusters`` of a zone of\n  the noise) and one that is fainter where the zone holds more tissue (``thin_power``), a\n  share of its flow"),
("own that such a slab loses in the place of those of the display (``removal_background``), a\n","own that such a slab loses in the place of the local one of the display\n  (``removal_background``), a\n"),
("  these ten that is off leaves","  these twelve that is off leaves"),
])
edit("src/vivarium_eye_vessels/octa/presets.py",[
("were matched to published pictures and with ten forms that the six others do not hold","were matched to published pictures and with twelve forms that the six others do not hold"),
('"of what its pictures do not show, was found with the ten forms that this preset "','"of what its pictures do not show, was found with the twelve forms that this preset "'),
])
