E = [
# head
('''has its three beds
laid in lines by ``retina/lines.py``: the superficial one between the side trees, the deep one
about the crowns that ``retina/crowns.py`` grows at the feet of the collecting venules. What a
forest is, what a crown is and what a bed in lines is, the tests of the three modules hold
(``test_retina_side_trees.py``, ``test_retina_crowns.py``, ``test_retina_lines.py``), how a
branch draws its vessel to its side ``test_retina_capillaries_corners.py``, and what the drawn
table, the plan, the fields, the places and the layers make of side trees those of these
modules (``test_retina_drawn_table.py``, ``test_retina_wiring.py``, ``test_retina_fields.py``,
``test_retina_places.py``, ``test_retina_layers.py``). By how much a vessel is wider for what
drains through it holds ``test_retina_drains.py``. Here a field is held as a whole.
''',
'''has its three beds
laid in lines by ``retina/lines.py``: the superficial one between the side trees, the deep one
on the ways that ``retina/downhill.py`` finds to the crowns that ``retina/crowns.py`` grows at
the feet of the collecting venules. What a forest is, what a crown is, what a way is and what a
bed in lines is, the tests of the four modules hold (``test_retina_side_trees.py``,
``test_retina_crowns.py``, ``test_retina_downhill.py``, ``test_retina_lines.py``), how a
branch draws its vessel to its side ``test_retina_capillaries_corners.py``, and what the drawn
table, the plan, the fields, the places and the layers make of side trees those of these
modules (``test_retina_drawn_table.py``, ``test_retina_wiring.py``, ``test_retina_fields.py``,
``test_retina_places.py``, ``test_retina_layers.py``). By how much a vessel is wider for what
drains through it holds ``test_retina_drains.py``. Here a field is held as a whole.
'''),
('''    crowns,
    drains,
    fields,
    interchange,
    layers,
    lines,
''', '''    crowns,
    downhill,
    drains,
    fields,
    interchange,
    layers,
    lines,
'''),
('''            *("middle_", "deep_line_", "deep_edge_", "deep_patch_", "pathway_lumen"),
            *("deep_rim_", "deep_drain_", "deep_sway_", "deep_held_"),
''', '''            *("middle_", "deep_line_", "deep_edge_", "deep_patch_", "pathway_lumen"),
            *("deep_rim_", "deep_drain_", "deep_sway_", "deep_held_", "downhill_"),
'''),
('''    # small crowns, corners and lines, so that the little halo is as wide as they ask
    **dict(crown_longest=0.14, crown_shortest=0.04, crown_clear=0.025, crown_free=0.03),
    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
    "deep_line_lumen_along": 0.1,
}
''', '''    # small crowns, corners and lines and ways that begin early, so that the little halo is as
    # wide as they ask
    **dict(crown_longest=0.14, crown_shortest=0.04, crown_clear=0.025, crown_free=0.03),
    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
    **dict(deep_line_lumen_along=0.1, downhill_from_mm2=0.0007),
}
'''),
# the rules and their parameters
('''        (crowns.Rule(), "crown_", capillaries._crown_rule),
        (drains.Rule(), "deep_drain_", capillaries._drainage_rule),
    ],
    ids=["the trees", "the lines", "the crowns", "the drainage"],
)
def test_every_number_of_the_four_rules_is_the_parameter_of_its_name(
    rule: Any, prefix: str, made: Callable[[dict[str, Any]], Any]
) -> None:
    """The module of the trees, that of the lines, that of the crowns and that of the drainage
    know no parameters: a field makes their rules of the parameters of the beds, every number
    of the one of the rule that follows ``side_tree_``, ``line_``, ``crown_`` or
    ``deep_drain_`` in its name. With the defaults the four rules are those of the modules as
    they stand; and another value of one parameter is another value of that number of the rule
    and of no other."""
    assert made(capillaries.parameters()) == rule
    names = [entry.name for entry in dataclasses.fields(rule)]
    assert len(names) > 20 or names == ["power", "unit", "held"]
''', '''        (crowns.Rule(), "crown_", capillaries._crown_rule),
        (downhill.Rule(), "downhill_", capillaries._way_rule),
        (drains.Rule(), "deep_drain_", capillaries._drainage_rule),
    ],
    ids=["the trees", "the lines", "the crowns", "the ways", "the drainage"],
)
def test_every_number_of_the_five_rules_is_the_parameter_of_its_name(
    rule: Any, prefix: str, made: Callable[[dict[str, Any]], Any]
) -> None:
    """The module of the trees, that of the lines, that of the crowns, that of the ways and
    that of the drainage know no parameters: a field makes their rules of the parameters of the
    beds, every number of the one of the rule that follows ``side_tree_``, ``line_``,
    ``crown_``, ``downhill_`` or ``deep_drain_`` in its name. With the defaults the five rules
    are those of the modules as they stand; and another value of one parameter is another value
    of that number of the rule and of no other."""
    assert made(capillaries.parameters()) == rule
    names = [entry.name for entry in dataclasses.fields(rule)]
    of_a_few = {
        "deep_drain_": ["power", "unit", "held"],
        "downhill_": ["from_mm2", "road", "reach", "weak", "weak_mm", "edge_mm"],
    }
    assert names == of_a_few[prefix] if prefix in of_a_few else len(names) > 20
'''),
# what is off
('''def test_with_the_numbers_that_switch_them_off_five_rules_are_asked_nothing(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Five rules have a number with which they are off: the bend at which a branch leaves its
    vessel (``side_tree_bend_within``), the calm of the lines at the inner edge of their bed
    (``line_edge_calm``, and ``deep_line_edge_calm`` of the two deeper ones), the corners that
    vessels make at their branches (``side_tree_pull_um``), the lumens that whole lines have in
    common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper beds) and
    the fine capillaries across gaps (``line_gap`` and ``deep_line_gap``; a ``line_gap_most``
    above 0 does nothing then). With all of them so the little field
    is built without a place being weighed as a bend, without a foot of a branch being looked
    for, without a line being followed through a junction and without a gap being looked for, no
    bed is told of a calm, and it is a network, another one than with the rules. Its courses
    are, to the bit, those that the waviness of the tissue leaves.
''', '''def test_with_the_numbers_that_switch_them_off_six_rules_are_asked_nothing(
    little: Little, capillary_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Six rules have a number with which they are off: the bend at which a branch leaves its
    vessel (``side_tree_bend_within``), the calm of the lines at the inner edge of their bed
    (``line_edge_calm``, and ``deep_line_edge_calm`` of the two deeper ones), the corners that
    vessels make at their branches (``side_tree_pull_um``), the lumens that whole lines have in
    common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper beds), the
    fine capillaries across gaps (``line_gap`` and ``deep_line_gap``; a ``line_gap_most``
    above 0 does nothing then) and the ways of the deep bed (``downhill_from_mm2``). With all of
    them so the little field is built without a place being weighed as a bend, without a foot of
    a branch being looked for, without a line being followed through a junction, without a gap
    being looked for and without a way being laid, no bed is told of a calm, and it is a
    network, another one than with the rules. Its courses are, to the bit, those that the
    waviness of the tissue leaves.
'''),
('''        **dict.fromkeys(("side_tree_pull_um", "line_gap", "deep_line_gap"), 0.0),
    }
    assert capillaries.PARAMS["line_gap_most"] > 0.0
''', '''        **dict.fromkeys(("side_tree_pull_um", "line_gap", "deep_line_gap"), 0.0),
        "downhill_from_mm2": 0.0,
    }
    assert capillaries.PARAMS["line_gap_most"] > 0.0
'''),
('''    monkeypatch.setattr(lines, "_across_the_gaps", not_to_be_asked)
    monkeypatch.setattr(lines, "lay", noted(lines.lay, laid))
''', '''    monkeypatch.setattr(lines, "_across_the_gaps", not_to_be_asked)
    monkeypatch.setattr(downhill, "towards_the_feet", not_to_be_asked)
    monkeypatch.setattr(downhill, "streams", not_to_be_asked)
    monkeypatch.setattr(lines, "lay", noted(lines.lay, laid))
'''),
# the deep bed of the little field
('''def test_the_deep_bed_is_laid_in_lines_about_the_crowns_of_its_feet(little: Little) -> None:
''', '''def test_the_deep_bed_is_laid_on_the_ways_to_the_crowns_of_its_feet(little: Little) -> None:
'''),
('''    a foot that is asked: twice ``crown_longest`` and ``crown_clear``. In a second call the
    crowns of those of them are grown that say something of the direction of a line that is
    saved: they come to the lines as vessels beyond the box, on which none stands.
''', '''    a foot that is asked: twice ``crown_longest`` and ``crown_clear``. In a second call the
    crowns of those of them are grown that say something of a line that is saved, of its
    direction or of the ways that lead to it: they come to the lines as vessels beyond the box,
    each with the node before it, on which no line stands. Of the three beds the deep one alone
    is given the numbers of its ways.
'''),
('''    # how far from what is saved the foot of a crown can lie that a line of it reads
    reads = p["deep_line_sight"] + p["crown_longest"] + 6.5 * p["deep_line_smooth"]
''', '''    # how far from what is saved the foot of a crown can lie that a line of it reads: by its
    # direction, and by the ways that lead to it
    ways = capillaries._way_rule(p)
    assert [call["ways"] for call in little.asked["lay"]] == [None, None, ways]
    of_the_direction = p["deep_line_sight"] + 6.5 * p["deep_line_smooth"]
    of_the_ways = ways.reads(laid["rule"].cell)
    assert of_the_ways > of_the_direction
    reads = of_the_ways + p["crown_longest"]
'''),
('''    for name in ("x", "y", "along_x", "along_y"):
        assert np.array_equal(getattr(beyond, name), getattr(made_beyond, name)), name
''', '''    for name in ("x", "y", "along_x", "along_y", "parent"):
        assert np.array_equal(getattr(beyond, name), getattr(made_beyond, name)), name
'''),
]
