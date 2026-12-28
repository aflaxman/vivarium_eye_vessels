E = [
    ("            return lines._angles(BED_KEY, guides, coarse, fine, outside, edge, rule)\n",
     "            return lines._angles(BED_KEY, guides, coarse, fine, outside, edge, None, rule)\n"),
    ("from vivarium_eye_vessels.retina import beds, interchange, lines, tissue\n",
     "from vivarium_eye_vessels.retina import beds, downhill, interchange, lines, tissue\n"),
    ("*The planted tissue* (``PLANTED``) has all that a bed can meet:",
     "*Lines that are ways* (``WAYS``) run to the feet of the veins of a bed, which are planted here as\n"
     "small crowns of straight branches. They are counted against the ways themselves, and against\n"
     "the lines of the same bed that is told of no way.\n\n"
     "*The planted tissue* (``PLANTED``) has all that a bed can meet:"),
    ("""    "a box of three": (dict(box=(0.0, 1.0, 0.0)), NO_BOX),
""", """    "a dictionary for the ways": (
        dict(ways={}),
        "^The ways on which a bed in lines drains are a downhill.Rule, or None; got dict",
    ),
    "a box of three": (dict(box=(0.0, 1.0, 0.0)), NO_BOX),
"""),
    ("""    \"\"\"``lay`` refuses, with the name of the argument: numbers that are no ``Rule``, banks
    and vessels beyond the box that are no ``Banks``, places that are none or not the banks in
    their order, a function
    that is none or that does not give one finite number, or one truth value, for every
    place, a box that is not four finite numbers with x0 <= x1 and y0 <= y1 or whose lattice
    has more than 2^24 cells, and a capillary lumen that is none.\"\"\"
""", """    \"\"\"``lay`` refuses, with the name of the argument: numbers that are no ``Rule``, numbers of
    the ways that are no ``downhill.Rule``, banks and vessels beyond the box that are no
    ``Banks``, places that are none or not the banks in their order, a function that is none or
    that does not give one finite number, or one truth value, for every place, a box that is
    not four finite numbers with x0 <= x1 and y0 <= y1 or whose lattice has more than 2^24
    cells, and a capillary lumen that is none.\"\"\"
"""),
]
