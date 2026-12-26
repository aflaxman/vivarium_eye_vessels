"""The slow drift of the lumens of the superficial bed as two new parameters (in /dev/shm/next)."""
import re, pathlib
R = pathlib.Path("/dev/shm/next/src/vivarium_eye_vessels/retina")
def swap(path, old, new, count=1):
    text = path.read_text(); assert text.count(old) == count, (path.name, old[:60], text.count(old)); path.write_text(text.replace(old, new))
p = R / "bed_params.py"
swap(p, """    # share of the waviness of the tissue that a node of a line takes
    line_waviness=0.21,
""", """    # share of the waviness of the tissue that a node of a line takes
    line_waviness=0.21,
    # standard deviation of the logarithm of the lumens of the superficial bed from place to
    # place, its lines and its ring among them, and mm: the wavelengths of that. The mean grey
    # over 0.2 to 0.3 mm of published pictures of the superficial slab, free of its wide
    # vessels, goes up and down over the field by more than the lines alone let it
    superficial_patch_sd=0.12,
    superficial_patch_lengths=(0.8, 2.0),
""")
swap(p, "    # side_tree_*, line_*, middle_*, crown_* and deep_line_*, deep_edge_*, deep_patch_*: the\n", "    # side_tree_*, line_*, middle_*, crown_* and deep_line_*, deep_edge_*, *_patch_*: the\n")
c = R / "capillaries.py"
swap(c, """# deeper beds that are grown; in ``patch`` those of the lumens of the deep and of the
# intermediate bed, behind those of the lengths that are asked of the three beds; in
# ``levels`` that of the depth of the intermediate bed.
""", """# deeper beds that are grown; in ``patch`` those of the lumens of the deep, of the
# intermediate and of the superficial bed, behind those of the lengths that are asked of the
# three beds; in ``levels`` that of the depth of the intermediate bed.
""")
swap(c, "# The noises of the two deeper beds in lines, by their numbers in a stream that holds others:\n", "# The noises of the beds in lines, by their numbers in a stream that holds others:\n")
swap(c, "_LUMENS_OF_THE_DEEP_LINES, _LUMENS_OF_THE_MIDDLE_LINES = 3, 4\n", "_LUMENS_OF_THE_DEEP_LINES, _LUMENS_OF_THE_MIDDLE_LINES = 3, 4\n_LUMENS_OF_THE_SUPERFICIAL_LINES = 5\n")
swap(c, """        two_lengths("middle_level_lengths"),
        (
            "middle_patch_sd",
""", """        two_lengths("middle_level_lengths"),
        (
            "superficial_patch_sd",
            0.0 <= p["superficial_patch_sd"] <= most,
            f"a spread from 0 to {most:g}",
        ),
        two_lengths("superficial_patch_lengths"),
        (
            "middle_patch_sd",
""")
swap(c, """    The bed is asked its length as the fields give it and has the depth of the layer model:
    it is not lowered under the drawn vessels, whose walls its lines meet. No line stands
    within 1.03 disc radii of the centre of the disc.\"\"\"
    of_box = _made(build.fields)
""", """    The bed is asked its length as the fields give it and has the depth of the layer model:
    it is not lowered under the drawn vessels, whose walls its lines meet. No line stands
    within 1.03 disc radii of the centre of the disc. Its vessels are wider and narrower from
    place to place, by a factor whose logarithm is a noise of the tissue of
    ``superficial_patch_sd``.\"\"\"
    of_box, p = _made(build.fields), build.params
""")
swap(c, """        can_dive=_stands(build, _INTERMEDIATE),
        warp=of_box.warp_share,
    )
    _write_bed(build, _SUPERFICIAL, at, bed)
""", """        can_dive=_stands(build, _INTERMEDIATE),
        warp=of_box.warp_share,
    )
    lengths = p["superficial_patch_lengths"]
    patch = _wave(build, "patch", lengths, _LUMENS_OF_THE_SUPERFICIAL_LINES)
    bed = _wider_from_place_to_place(
        bed, lambda x, y: np.exp(p["superficial_patch_sd"] * patch(x, y))
    )
    _write_bed(build, _SUPERFICIAL, at, bed)
""")
swap(c, """    if wider is not None:
        middle = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
        bed = dataclasses.replace(bed, radius=bed.radius * wider(*middle))
    _write_bed(build, label, standing, bed)
""", """    if wider is not None:
        bed = _wider_from_place_to_place(bed, wider)
    _write_bed(build, label, standing, bed)
""")
swap(c, """def _bed_in_lines(build: _Build, standing: beds.Places) -> _Build:
""", """def _wider_from_place_to_place(bed: beds.Bed, wider: beds.Field) -> beds.Bed:
    \"\"\"A bed in lines with the lumen of every piece multiplied by the number that ``wider``
    gives its middle.\"\"\"
    middle = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
    return dataclasses.replace(bed, radius=bed.radius * wider(*middle))


def _bed_in_lines(build: _Build, standing: beds.Places) -> _Build:
""")
