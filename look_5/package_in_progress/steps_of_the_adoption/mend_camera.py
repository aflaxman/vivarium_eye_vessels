"""What the reviewers of 26 Dec found in octa/: the code and its texts."""
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
SRC = WT / "src/vivarium_eye_vessels"


def put(path, pairs):
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (path.name, text.count(old), old[:90])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


put(
    SRC / "octa/compose.py",
    [
        (
            """        if share + zone.rows > 0:
            field = np.sqrt(1.0 - share - zone.rows) * field
""",
            """        if share + zone.rows > 0:
            # two shares that make 1 together can leave a last digit below 0
            field = np.sqrt(max(1.0 - share - zone.rows, 0.0)) * field
""",
        ),
        (
            """tissue of the zone shows more of it. And with ``clusters`` of a share c above 0 the normal
numbers of its field are the root of 1 - c times those above and the root of c times others
that are correlated over the reach of the clusters: what lies near to each other is noisier
or stiller together, and the law of the noise at one A-scan stays. So it does with ``rows``,
the share that a row has in common, by which faint lines run along the B-scans. Thicknesses are
counted from the inner surface down: where the rule of a zone or of a slab puts a bound above that surface, as
the rule of the deep slab of an AngioVue does in the foveal pit, the part above it is no
tissue.
""",
            """tissue of the zone shows more of it. With ``clusters`` of a share c above 0 a part c of the
variance of its field belongs to normal numbers that are correlated over the reach of the
clusters: what lies near to each other is noisier or stiller together. And with ``rows`` of a
share d above 0 a part d of it belongs to one normal number for every row, so that faint lines
run along the B-scans. The numbers above then have the rest, and the law of the noise at one
A-scan stays, as long as the clusters reach over a small part of the field.

Thicknesses are counted from the inner surface down: where the rule of a zone or of a slab puts
a bound above that surface, as the rule of the deep slab of an AngioVue does in the foveal pit,
the part above it is no tissue.
""",
        ),
        (
            """    taken through the distribution function of the normal law. In a zone with ``clusters`` of
    a share c above 0 the root of 1 - c times these numbers and the root of c times others are
    taken through it, those of the key (1, Z) under a Gaussian of the reach of the clusters,
    brought to the same standard deviation. A share ``rows`` of the variance likewise belongs to
    normal numbers of which every row has one, those of the key (2, Z). Every slab of the scan
    shares the two fields. A correlation over more than 256 pixels raises
    ``ValueError`` before an array is made.
""",
            """    taken through the distribution function of the normal law. In a zone with ``clusters`` of
    a share c and with ``rows`` of a share d what is taken through it is the root of 1 - c - d
    times these numbers, the root of c times others, those of the key (1, Z) under a Gaussian
    of the reach of the clusters, brought to the same standard deviation, and the root of d
    times those of the key (2, Z), of which every row has one. Every slab of the scan shares
    the two fields. A correlation over more than 256 pixels raises ``ValueError`` before an
    array is made.
""",
        ),
    ],
)
put(
    SRC / "octa/acquire.py",
    [
        (
            """            for name in ("corr_fast_px", "corr_slow_px")
        ]
    for name, value, fits, takes in fields:
""",
            """            for name in ("corr_fast_px", "corr_slow_px")
        ]
        reach = zone.clusters[1]
        fits = reach <= _MOST_SIGMA_PX * pitch_um
        takes = f"a share and a sigma of {widest} of the picture"
        fields.append((f"noise.{number}.clusters", zone.clusters, fits, takes))
    for name, value, fits, takes in fields:
""",
        ),
    ],
)
put(
    SRC / "octa/randomise.py",
    [
        (
            """``motion_shape``, and ``plex_3mm_matched`` the spread of the black, ``black_shift_sd``: as
many grey levels under its low white as the spread of the randomiser is under that of
``plex_3mm``. ``presets.RANDOMISER_EVIDENCE`` says where these numbers come from.
""",
            """``motion_shape``, and ``plex_3mm_matched`` the spread of the black, ``black_shift_sd``: as
large a share of its low white as the spread of the randomiser is of that of ``plex_3mm``.
``presets.RANDOMISER_EVIDENCE`` says where these numbers come from.
""",
        ),
        (
            """    *key]))``. ``key`` tells the generators of one stream apart: a random field of the
    acquisition gives the number of its volume and an index (the number of its depth
    cell plus 1000, the number of its noise zone, or 0), the randomiser gives nothing.
""",
            """    *key]))``. ``key`` tells the generators of one stream apart: a random field of the
    acquisition gives the number of its volume and an index (the number of its depth
    cell plus 1000, or 0), one of the static noise 0, 1 (its clusters) or 2 (its rows) and
    the number of its zone, the randomiser gives nothing.
""",
        ),
    ],
)
put(
    SRC / "octa/presets.py",
    [
        ('    "rows",\n    "thin_power",\n    "background_most",\n', '    "rows",\n    "background_most",\n'),
        (
            """    "drift_back": (0.0, 1.0),
}
""",
            """    "drift_back": (0.0, 1.0),
    "thin_power": (0.0, 10.0),
}
""",
        ),
        (
            """    the B-scans. Neither changes the law of the noise at one A-scan; the two shares together
    are at most 1, and a share of clusters above 0 comes with a length above 0. With
    ``thin_power`` above 0 the noise is the stronger the less tissue of the zone the slab
    holds: it is multiplied by that thickness over 100 um, held at 10 um and more, to the
    power of minus ``thin_power``.
""",
            """    the B-scans. Neither changes the law of the noise at one A-scan, clusters as long as they
    reach over a small part of the field (a tenth of its side or less); the two shares together
    are at most 1, and a share of clusters above 0 comes with a length above 0. With
    ``thin_power`` above 0 the noise is the stronger the less tissue of the zone the slab
    holds: it is multiplied by that thickness over 100 um, held at 10 um and more, to the
    power of minus ``thin_power``, which is 10 at the most.
""",
        ),
        ("0, the default: none). Five more forms are fields of the records\n", "0, the default: none). Six more forms are fields of the records\n"),
        (
            """evidence that hold for its scans in the place of those of the randomiser. A preset
that brings nothing has an empty entry in both. ``plex_3mm_matched`` brings the spread of
the black between its scans: its white lies far lower than that of ``plex_3mm``, and a
shift of the black that is a few grey levels there would be several times as many here.
The number is computed from the two whites.
""",
            """evidence that hold for its scans in the place of those of the randomiser. A preset
that brings nothing has an empty entry in both. ``plex_3mm_matched`` brings the spread of
the black between its scans: its white lies far lower than that of ``plex_3mm``, and it has
the same share of its white. The number is computed from the two whites.
""",
        ),
        (
            """# every other number of it is that of plex_3mm. They are numbers of the four searches that
# the entries below name, to three digits, but for those that no search looked for (the soft
# edge of the gaps and the offsets of rows), for the likeness of the speckle of neighbouring
# A-scans, which readers chose, for the place at which the two slabs meet and for the drift
# of the eye. Four of its places are one number: where the superficial slab ends the deep one
# begins, and the two noise zones meet there.
""",
            """# every other number of it is that of plex_3mm. They are numbers of the four searches that
# the entries below name, to three digits, but for those that no search looked for (the soft
# edge of the gaps, the offsets of rows and what is left of a tail), for the clusters and the
# rows of the noise, which counts set, for the likeness of the speckle of neighbouring A-scans,
# which readers chose, for the place at which the two slabs meet and for the drift of the eye.
# Four of its places are one number: where the superficial slab ends the deep one begins, and
# the two noise zones meet there.
""",
        ),
        (
            """        "By which power of the tissue that the zone holds at a place its static noise is fainter "
        "there, 1 at 100 um: the slab averages over its depth, and the tissue is thinnest in the "
        f"middle of the fovea. {_THE_COURSE}"
""",
            """        "By which power of the tissue that the zone holds at a place its static noise is fainter "
        "there, 1 at 100 um. The tissue is thinnest in the middle of the fovea. That the grain "
        "of the device goes with the tissue is assumed, and what in it does that was not "
        f"measured. {_THE_COURSE}"
""",
        ),
    ],
)
