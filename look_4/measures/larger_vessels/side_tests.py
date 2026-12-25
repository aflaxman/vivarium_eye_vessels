F="tests/test_retina_capillaries_side_trees.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
ch('''# beds differ from that, and those of the crowns.
OF_THE_TREES,''','''# beds and the vessels between them differ from that, and those of the crowns.
OF_THE_TREES,''')
ch('''        ("middle_", "deep_line_", "deep_edge_", "deep_patch_"),
        ("crown_",),''','''        ("middle_", "deep_line_", "deep_edge_", "deep_patch_", "pathway_lumen"),
        ("crown_",),''')
ch('''OF_THE_LEVEL, OF_THE_EDGE, OF_THE_LUMENS = ("levels", 0), ("edge", 2), ("patch", 3)
''','''OF_THE_LEVEL, OF_THE_EDGE, OF_THE_LUMENS = ("levels", 0), ("edge", 2), ("patch", 3)
OF_THE_LUMENS_ABOVE = ("patch", 4)
''')
ch('''    """Another value for one number of a rule, near the one that it has and of its kind,
    with which the rule can be made."""
    value = getattr(rule, name)
    for way in (1, -1, 10):
''','''    """Another value for one number of a rule, near the one that it has and of its kind,
    with which the rule can be made; the share of a gap from which one is crossed is 0 or at
    least 0.4, and is moved as far as that."""
    value = getattr(rule, name)
    for way in (1, -1, 10, 500):
''')
ch('''def test_with_the_numbers_that_switch_them_off_five_rules_are_asked_nothing(
''','''def test_with_the_numbers_that_switch_them_off_seven_rules_are_asked_nothing(
''')
ch('''    """Five rules have a number with which they are off: the eddies that turn the drawn
''','''    """Seven rules have a number with which they are off: the eddies that turn the drawn
''')
ch('''    vessels make at their branches (``side_tree_pull_um``) and the lumens that whole lines
    have in common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper
    beds). With all of them so the little field is built without an eddy being drawn, without
    a place being weighed as a bend, without a foot of a branch being looked for and without a
    line being followed through a junction, no bed is told of a calm, and it is a network,
    another one than with the rules. Its courses are, to the bit, those that the waviness of
    the tissue leaves.
''','''    vessels make at their branches (``side_tree_pull_um``), the lumens that whole lines
    have in common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper
    beds), the arms of the crowns that go on in the lines (``deep_line_run_on``) and the fine
    capillaries across gaps (``deep_line_gap``). With all of them so the little field is built
    without an eddy being drawn, without a place being weighed as a bend, without a foot of a
    branch being looked for, without a line being followed through a junction and without a
    gap being looked for, no bed is told of a calm, and it is a network, another one than with
    the rules. Its courses are, to the bit, those that the waviness of the tissue leaves.
''')
ch('''        "side_tree_pull_um": 0.0,
    }

    def not_to_be_asked(''','''        "side_tree_pull_um": 0.0,
        **dict.fromkeys(("deep_line_run_on", "deep_line_gap"), 0.0),
    }

    def not_to_be_asked(''')
# the venule that goes up from a foot
ch('''    beds goes up to the place of the pathway in the intermediate bed, or to the terminal where
    it has none, with ``crown_venule`` capillary lumens; without side trees it has ``v3``.
''','''    beds goes up to the place of the pathway in the intermediate bed, or to the terminal where
    it has none, with ``crown_venule`` capillary lumens; without side trees it has ``v3``.
    It and every other vessel of a pathway between the beds have the share ``pathway_lumen``
    of the lumen of its kind.
''')
ch('''    lumen = 0.5 * field.lumen * p["crown_venule"]
    assert graph.radius[from_a_foot] == pytest.approx(lumen, rel=1e-12)
''','''    share = 0.5 * field.lumen * p["pathway_lumen"]
    assert graph.radius[from_a_foot] == pytest.approx(share * p["crown_venule"], rel=1e-12)
    others = {VENULE_BETWEEN_BEDS: ("v2", "crown_venule"), ARTERIOLE_BETWEEN_BEDS: ("a2", "a3")}
    for of_a_role, kinds in others.items():
        some = graph.radius[(graph.role == of_a_role) & (graph.pathway >= 0)] / share
        of_kinds = np.array([p[kind] for kind in kinds])
        nearest = np.abs(some[:, None] - of_kinds).argmin(axis=1)
        assert some == pytest.approx(of_kinds[nearest], rel=1e-12), of_a_role
        assert set(nearest.tolist()) == {0, 1}, of_a_role
''')
ch('''    second count is 0. By lumen the venule that goes up from a foot is found as long as the
    least lumen is not above its ``crown_venule`` capillary lumens, with that lumen, and none is
    where it is above."""
    net = capillary_anatomy.network(*field.result)
    lumen_um = 1e3 * field.lumen * bed_params.PARAMS["crown_venule"]
''','''    second count is 0. By lumen the venule that goes up from a foot is found as long as the
    least lumen is not above its own, ``pathway_lumen`` of ``crown_venule`` capillary lumens,
    with that lumen, and none is where it is above."""
    net, p = capillary_anatomy.network(*field.result), bed_params.PARAMS
    lumen_um = 1e3 * field.lumen * p["crown_venule"] * p["pathway_lumen"]
''')
ch('''    below &= of_box.length(INTERMEDIATE, x, y) >= build.params["least_length"]
    assert np.array_equal(laid["can_dive"](x, y), below) and 0 < below.mean() < 1
''','''    below &= of_box.length(INTERMEDIATE, x, y) >= build.params["least_length"]
    at_its_edge = of_box.outside(INTERMEDIATE, x, y) <= build.params["middle_edge_farther"]
    assert (below & at_its_edge).any()
    below &= ~at_its_edge
    assert np.array_equal(laid["can_dive"](x, y), below) and 0 < below.mean() < 1
''')
ch('''    below &= of_box.length(DEEP, x, y) >= p["least_length"]
    assert np.array_equal(laid["can_dive"](x, y), below) and 0 < below.mean() < 1
''','''    below &= of_box.length(DEEP, x, y) >= p["least_length"]
    out = outside_the_deep_lines(build, x, y)
    assert (below & (out < 0.0)).any()
    below &= out > 0.0
    sure = np.abs(out) > 1e-9
    assert np.array_equal(laid["can_dive"](x, y)[sure], below[sure]) and 0 < below.mean() < 1
''')
ch('''    a place lies outside the edge at which its lines begin, ``middle_edge_farther`` outside the
    inner edge of the bed; that a line may leave the plane where the deep bed
    stands, and that one rises where none does;''','''    a place lies outside the edge at which its lines begin, ``middle_edge_farther`` outside the
    inner edge of the bed; that a line may leave the plane where the lines of the deep bed
    stand, and that one rises where none do;''')
ch('''        **dict(line_left_out=1.0, line_left_out_most=0.0, deep_line_left_out=1.0),
''','''        **dict(line_left_out=1.0, line_left_out_most=0.0, deep_line_left_out=1.0),
        "deep_line_gap": 0.0,
''')
ch('''    """With numbers that leave out every line the three beds have none, and the intermediate one
    not a node.''','''    """With numbers that leave out every line and cross no gap the three beds have none, and the
    intermediate one not a node.''')
ch('''    little_ones = {"crown_longest": 0.25}
''','''    little_ones = {"crown_longest": 0.25, "deep_line_run_on": 0.4}
''')
# refusals
ch('''            ("crown_venule", 0.0, "a number above 0"),
            ("crown_venule", -1.6, "a number above 0"),
''','''            ("middle_patch_sd", -0.1, "a spread from 0 to 5"),
            ("middle_patch_sd", 5.1, "a spread from 0 to 5"),
            *(
                (
                    "middle_patch_lumens",
                    value,
                    "a number above 0 and of at most 1, and one from 1 up",
                )
                for value in ((0.0, 1.5), (1.1, 1.5), (0.2, 0.9))
            ),
            ("crown_venule", 0.0, "a number above 0"),
            ("crown_venule", -1.6, "a number above 0"),
            ("pathway_lumen", 0.0, "a number above 0"),
''')
ch('''                    "middle_level_lengths",
                    "deep_edge_lengths",
''','''                    "middle_level_lengths",
                    "middle_patch_lengths",
                    "deep_edge_lengths",
''')
ch('''            ("lumen_tie", 5.1, "at most 5 times that of a line; got 5.1"),
        )
''','''            ("lumen_tie", 5.1, "at most 5 times that of a line; got 5.1"),
            ("run_on", -0.01, "0 or more; got -0.01"),
            ("run_on", 1.01, "at most 1 mm; got 1.01"),
            ("gap", 0.39, "0 or at least 0.4 of the distance of the lines; got 0.39"),
        )
''')
ch('''    bed that goes up and down by more than 50 um, lines of the deep bed that begin inside its
    edge or more than 0.5 mm outside it, waves that are turned and a venule without a lumen; and
''','''    bed that goes up and down by more than 50 um or whose lumens are held between numbers of
    which none is 1 or between, lines of the deep bed that begin inside its edge or more than
    0.5 mm outside it, waves that are turned and a venule without a lumen; and
''')
# the new test of the patches
ch('''def test_a_field_of_whose_beds_no_line_stands_is_a_field(
''','''def test_the_lumens_of_the_intermediate_bed_change_from_place_to_place(little: Little) -> None:
    """The lumens of the intermediate bed are those of its lines times a factor of the place,
    whose logarithm is a smooth noise of the tissue of ``middle_patch_sd`` with wavelengths
    between the two ``middle_patch_lengths``, held between the two ``middle_patch_lumens``. The
    noise is another one than that of the lumens of the deep bed. A place that is a node of two
    pieces is no place of a piece: a factor is that of the middle of each."""
    build, laid = little.build, little.asked["lay"][1]["returned"]
    p, bed = build.params, build.beds[INTERMEDIATE].bed
    x, y = (0.5 * (of[bed.a] + of[bed.b]) for of in (bed.x, bed.y))
    noise = noise_of(build, OF_THE_LUMENS_ABOVE, p["middle_patch_lengths"], x, y)
    factor, (least, most) = np.exp(p["middle_patch_sd"] * noise), p["middle_patch_lumens"]
    held = np.minimum(np.maximum(factor, least), most)
    assert bed.radius == pytest.approx(laid.radius * held, rel=1e-9)
    assert (factor > most).any() and held.min() < 0.8 and len(held) > 500
    of_the_deep = noise_of(build, OF_THE_LUMENS, p["middle_patch_lengths"], x, y)
    assert np.abs(noise - of_the_deep).max() > 0.5


def test_a_field_of_whose_beds_no_line_stands_is_a_field(
''')
open(F,"w").write(t)
