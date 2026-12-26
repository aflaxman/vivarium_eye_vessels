"""What the reviewers of 26 Dec found in the documents and hangs on no number that is measured again."""
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(name, pairs):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:100])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


put(
    "docs/model.md",
    [
        ("so none of the six parameters of the\nlayers that belong to side trees (12.2)", "so none of the seven parameters of the\nlayers that belong to side trees (12.2)"),
        ("The configuration does not show the six: the section `layers` keeps its\n", "The configuration does not show the seven: the section `layers` keeps its\n"),
        ("on pictures and\nwith six parameters of the layers (12.2)", "on pictures and\nwith seven parameters of the layers (12.2)"),
        (
            "of the lines of a bed, of the depth, the edge and\nthe lumens of the deeper beds or of the ring",
            "of the lines of a bed and of their lumens, of the depth\nand the edge of the deeper beds or of the ring",
        ),
        (
            "the static noise of the zone is multiplied by the tissue that the zone holds there, in units of 100 um, to the power of minus this |",
            "the static noise of the zone is multiplied by the tissue of the zone that the slab holds there, 10 um at the least, in units of 100 um, to the power of minus this |",
        ),
        (
            "`background_most`, `drift_um` and either number of `background_wide`. Of the other forms it\nrefuses a `removal_loss`,",
            "`background_most`, `drift_um` and either number of `background_wide` and of the `clusters` of a\nnoise zone. Of a noise zone it refuses as well `clusters` with a share and no length, shares of\nclusters and `rows` that are more than 1 together or below 0, and a `thin_power` outside 0 to 10;\nclusters over more than 256 pixels are refused by the scan. Of the other forms it\nrefuses a `removal_loss`,",
        ),
        (
            "So\nwhere that zone is thin, or a slab holds little of it, the slab has less noise. The published\npictures behind `plex_3mm_matched` go the other way in their dark middle (13.3).\n",
            "So\nwhere that zone is thin, or a slab holds little of it, the slab has less noise. The published\npictures behind `plex_3mm_matched` go the other way in their dark middle (13.3), and with the form\n`thin_power` p above 0 all of the noise of a zone, `offset` and `scale` alike, is multiplied by\n(100 um / t)^p, t held at 10 um and more: a slab that holds less of the zone then shows more noise.\nTwo more forms change the field of a zone and not the law at one place. With `clusters` of a share c\nover a length s, and `rows` of a share d, the normal numbers of the zone are\n\n    z = sqrt(1 - c - d) z0 + sqrt(c) z1 + sqrt(d) z2 of the row\n\nwith z0 the numbers above, z1 others under a Gaussian of s, brought to the spread 1 as well, and z2\none number for every row. (The spread of z1 is taken over the field, so the law at one place holds\nas long as s is small beside the field, a tenth of its side or less.)\n",
        ),
        (
            "which is far lower, and whose display leaves a large part of the pixels of a nominal superficial\npicture at 0: where the black of a scan lies below 0 they all show at the grey of that shift.\nThe preset brings as many grey levels as the 0.01 V are under the other white: 0.01 V x its\nwhite / 1.08 V, to three digits. The package computes that number from the two whites, so a\nwhite that is set anew sets it anew.",
            "which is far lower, and whose display leaves a large part of the pixels of a nominal superficial\npicture at 0: where the black of a scan lies below 0 they all show at the grey of that shift.\nThe preset brings the same share of its white: 0.01 V x its white / 1.08 V, to three digits. The\npackage computes that number from the two whites, so a white that is set anew sets it anew. It is\nno equal number of grey levels, because the display of this preset is bent and its black lies above\n0: its entry of evidence says which grey a place without any signal has in a scan whose black is two\nstandard deviations low, under this preset and under `plex_3mm`.",
        ),
        ("| `noise` | the field of a noise zone | 0 and the zone |", "| `noise` | the field of a noise zone; its clusters; its rows | 0, 1 or 2, and the zone |"),
        (
            "standard deviation of 0.01 V, and for `plex_3mm_matched` of as much less as its white is lower\n(13.6), so that in about three drawn scans of ten of six of the presets the black lies a grey\nlevel or more below 0 (a grey level is 0.004 to 0.005 V on five of them, and as much less on that\none); the white of a display that lies next to its black comes to the same.",
            "standard deviation of 0.01 V, so that in about three drawn scans of ten of five of the presets\nthe black lies a grey level or more below 0 (a grey level is 0.004 to 0.005 V on them). For\n`plex_3mm_matched` that deviation is as much less as its white is lower (13.6), and its black lies\nabove 0, so that this comes in about one of 25; the white of a display that lies next to its black\ncomes to the same.",
        ),
        (
            "| a straight display curve is assumed (gamma 1): nothing in real pictures settles a bend |",
            "| a straight display curve is assumed on six presets (gamma 1). `plex_3mm_matched` has a bent one, a start value of the search on the greys of published pictures (13.3) and no finding on the display of the device |",
        ),
        (
            "the clusters and the six rules of the removal on four pairs of pictures, the superficial and the deep one of a scan each, and the others on five superficial pictures (the greys, the grain of the dark centre, how the brightness changes along a capillary; 13.3, and [validation.md](validation.md), section 7.9). Each form is a rule that a device may have. The drift was also read on the rows of single pictures; none of the others was read on a picture by itself, and which of them a device has is open |",
            "the clusters and the six rules of the removal on four pairs of pictures, the superficial and the deep one of a scan each, the faint lines, the noise that goes with the tissue and the two rules of the backgrounds on the superficial pictures of these pairs (the greys, the grain of the dark centre), and the gaps on five superficial pictures (how the brightness changes along a capillary; 13.3, and [validation.md](validation.md), section 7.9). Each form is a rule that a device may have. The drift and the faint lines were also read on the rows of the pictures by themselves; none of the others was, and which of them a device has is open |",
        ),
        ("(13.3); a straight display; the repeats of PLEX Elite at 6 mm,", "(13.3); a straight display, of six presets; the repeats of PLEX Elite at 6 mm,"),
    ],
)
put(
    "docs/validation.md",
    [
        ("and that the black of a preset with a lower white moves by as many grey levels as that of the preset that it was made of, by a number that follows from the two whites", "and that the black of a preset with a lower white moves by the same share of its white as that of the preset that it was made of, by a number that follows from the two whites"),
        (
            "for every reader. There every reader saw" if False else "distribution of greys outside the dark centre. There every reader saw ten to thirteen pictures,\nthe four published ones and two to four of each of the versions that a test had, was told that",
            "distribution of greys outside the dark centre. There every reader saw ten to thirteen pictures,\nthe four published ones and two to four of each of the versions that a test had, or in one test\neight of a single one, was told that",
        ),
        (
            "superficial slab and three of the deep one, eight readers each, two to eight pictures of a version\nof the model lay beside the four published ones. All were of versions before the numbers as they\nare now.",
            "superficial slab and three of the deep one, eight readers each, three or four pictures of each of\ntwo or three versions of the model lay beside the four published ones, and in the last test of the\nsuperficial slab eight of one version. All were of versions before the numbers as they are now.",
        ),
        (
            "were right. In the deep slab they were told apart by 0.75 to 1.00. **So eight pictures of the\nmodel beside four published ones were told from them nearly every time.**",
            "were right. In the deep slab they were told apart by 0.75 to 1.00. **So several pictures of the\nmodel beside four published ones were told from them in every test, and in the last one of the\nsuperficial slab nearly every time.**",
        ),
    ],
)
put(
    "README.rst",
    [
        ("the sections ``retinal_vasculature.layers`` (78\n", "the sections ``retinal_vasculature.layers`` (79\n"),
    ],
)
put(
    "CHANGELOG.rst",
    [
        (
            "ragged, and the pit and the inner edges of the two deeper beds are wider than high. The terminal\n     ring lies",
            "ragged, and the pit and the inner edges of the two deeper beds are longer along the horizontal\n     through the fovea than along the vertical. The terminal\n     ring lies",
        ),
    ],
)
