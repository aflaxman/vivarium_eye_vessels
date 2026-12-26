"""The arch of the drawn vessels near the fovea, with its checks and its tests: python edit_arch.py TREE   (a tree that has the lines of the trial already)"""
import sys; R=sys.argv[1]
def edit(name,pairs):
    s=open(R+"/"+name).read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+"/"+name,"w").write(s)
edit("src/vivarium_eye_vessels/retina/wiring.py",[
('''    share of the way between them. The avascular zone and the nerve head are not turned with
    the vessels. With ``away`` 0 nothing is turned.
''','''    share of the way between them. Nearer to the fovea vessels are turned the other way, by
    ``arch`` sin 2a towards the horizontal, whole out to the first of the two distances
    ``arch_mm`` and gone at the second: since a vessel that comes from above or below is turned
    the more the nearer it is, it arches past the fovea where those of the engine run towards
    it. That is a device of the drawing as well, chosen because the larger vessels of published
    pictures run towards the fovea no more often than round it. The two turns are added. The
    avascular zone and the nerve head are not turned with the vessels. With ``away`` and
    ``arch`` 0 nothing is turned.
'''),
('''    is one-to-one for every ``away`` below 0.5, in every eye, since on a circle about the fovea
    the order of the places stays; one of 0.5 and more is refused. An eddy is one-to-one
''','''    is one-to-one, in every eye, as long as it is below 0.5 at every distance, since on a
    circle about the fovea the order of the places stays then; numbers with which it is not are
    refused. An eddy is one-to-one
'''),
('''        by = np.zeros(far.shape)
        for turn, (whole, none) in ((self.away, self.away_mm), (-self.arch, self.arch_mm)):
            if turn:
                t = np.clip((far - whole) / (none - whole), 0.0, 1.0)
                by += turn * (1.0 - t * t * (3.0 - 2.0 * t))
        angle = angle + by * np.sin(2.0 * angle)
''','''        turn = _turn_at(far, self.away, self.away_mm, self.arch, self.arch_mm)
        angle = angle + turn * np.sin(2.0 * angle)
'''),
('''def _usual_shear_of_the_turn(away: float, whole: float, none: float) -> float:
    """How much the turn about the fovea of a :class:`Meander` with these numbers shears the
    tissue (mm a mm), root mean square over the places of the ring in which it fades, between
    the distances ``whole`` and ``none``: r times the change of the turn with r, the distance
    from the fovea, which is ``away`` sin 2a 6 t (1 - t) over the width of the ring, t being
    the share of the way through it."""
''','''def _turn_at(
    far: np.ndarray,
    away: float,
    away_mm: tuple[float, float],
    arch: float,
    arch_mm: tuple[float, float],
) -> np.ndarray:
    """By how much the drawn vessels are turned about the fovea at the distances ``far`` (mm)
    from it, in radians and at 45 degrees to the horizontal: above 0 away from it, below 0
    towards it."""
    turn = np.zeros(np.shape(far))
    for by, (whole, none) in ((away, away_mm), (-arch, arch_mm)):
        if by:
            t = np.clip((far - whole) / (none - whole), 0.0, 1.0)
            turn = turn + by * (1.0 - t * t * (3.0 - 2.0 * t))
    return turn


def _greatest_turn(p: dict[str, Any]) -> float:
    """The greatest of the turns about the fovea at any distance from it, in either
    direction, with the parameters of the beds."""
    ends = [*p["side_tree_away_mm"], *p["side_tree_arch_mm"]]
    far = np.r_[ends, np.linspace(0.0, max(ends), _DISTANCES)]
    of_turns = (p[f"side_tree_{name}"] for name in ("away", "away_mm", "arch", "arch_mm"))
    return float(np.abs(_turn_at(far, *of_turns)).max())


def _usual_shear_of_the_turn(away: float, whole: float, none: float) -> float:
    """How much a turn about the fovea of a :class:`Meander` with these numbers shears the
    tissue (mm a mm), root mean square over the places of the ring in which it fades, between
    the distances ``whole`` and ``none``: r times the change of the turn with r, the distance
    from the fovea, which is ``away`` sin 2a 6 t (1 - t) over the width of the ring, t being
    the share of the way through it."""
'''),
('''_TURN_FOLDS = 0.5
''','''_TURN_FOLDS = 0.5
# Distances from the fovea at which the greatest turn about it is looked for.
_DISTANCES = 2001
'''),
('''        (
            "side_tree_eddy",
            0.0 <= p["side_tree_eddy"] <= _GREATEST_EDDY,
''','''        ("side_tree_arch", p["side_tree_arch"] >= 0.0, "a turn from 0 radians up"),
        (
            "side_tree_arch_mm",
            0.0 <= p["side_tree_arch_mm"][0] < p["side_tree_arch_mm"][1],
            "two distances from 0 mm up, the shorter first",
        ),
        (
            "side_tree_eddy",
            0.0 <= p["side_tree_eddy"] <= _GREATEST_EDDY,
'''),
('''            f"{math.hypot(turn, shear):.3g}. With more than {_SHEARED_APART:g} drawn vessels, "
            "which are straight from row to row, come to cross others of their type."
        )
    return p
''','''            f"{math.hypot(turn, shear):.3g}. With more than {_SHEARED_APART:g} drawn vessels, "
            "which are straight from row to row, come to cross others of their type."
        )
    arch, (whole, none) = p["side_tree_arch"], p["side_tree_arch_mm"]
    greatest = _greatest_turn(p)
    if not greatest < _TURN_FOLDS:
        raise ValueError(
            f"Parameter 'side_tree_arch' of the capillary beds is {arch}: with a turn of "
            f"{away} radians the other way ('side_tree_away') the drawn vessels are turned "
            f"about the fovea by {greatest:.3g} radians at some distance from it. From "
            f"{_TURN_FOLDS} radians on the map of the drawn vessels folds."
        )
    bow = _usual_shear_of_the_turn(arch, whole, none)
    if not math.hypot(turn, bow, shear) <= _SHEARED_APART:
        raise ValueError(
            f"Parameter 'side_tree_arch_mm' of the capillary beds is {(whole, none)}: a turn "
            f"of {arch} radians ('side_tree_arch') that fades between these distances shears "
            f"the tissue there by {bow:.3g} mm a mm in the root mean square, and with the "
            "turn away from the horizontal ('side_tree_away') and the eddies "
            f"('side_tree_eddy') by {math.hypot(turn, bow, shear):.3g}. With more than "
            f"{_SHEARED_APART:g} drawn vessels, which are straight from row to row, come to "
            "cross others of their type."
        )
    return p
'''),
('''       the fovea away from the horizontal by ``side_tree_away``, whole and none at the two
       distances ``side_tree_away_mm``; turned about places of the tissue, which lie in a
''','''       the fovea away from the horizontal by ``side_tree_away``, whole and none at the two
       distances ``side_tree_away_mm``, and near the fovea towards it by ``side_tree_arch``,
       between the distances ``side_tree_arch_mm``; turned about places of the tissue, which
       lie in a
'''),
('''       the nerve head. With ``side_tree_away``, ``side_tree_eddy`` and
       ``side_tree_meander_um`` 0 the rows stay where they are.
''','''       the nerve head. With ``side_tree_away``, ``side_tree_arch``, ``side_tree_eddy`` and
       ``side_tree_meander_um`` 0 the rows stay where they are.
'''),
])
edit("tests/test_retina_drawn_table.py",[
('''# The 24 parameters that the rule has of its own, at their defaults''','''# The 26 parameters that the rule has of its own, at their defaults'''),
('''        side_tree_meander_lengths side_tree_meander_fade side_tree_away side_tree_away_mm
        side_tree_eddy side_tree_eddy_mm side_tree_eddy_every side_tree_eddy_within
''','''        side_tree_meander_lengths side_tree_meander_fade side_tree_away side_tree_away_mm
        side_tree_arch side_tree_arch_mm
        side_tree_eddy side_tree_eddy_mm side_tree_eddy_every side_tree_eddy_within
'''),
('''    "side_tree_away": 0.0,
    "side_tree_away_mm": (2.0, 3.6),
    "side_tree_eddy": 0.0,
''','''    "side_tree_away": 0.0,
    "side_tree_away_mm": (2.0, 3.6),
    "side_tree_arch": 0.0,
    "side_tree_arch_mm": (0.5, 1.6),
    "side_tree_eddy": 0.0,
'''),
('''# Values for sixteen of them with which the rule changes no lumen''','''# Values for seventeen of them with which the rule changes no lumen'''),
('''    "side_tree_away": 0.0,
    "side_tree_eddy": 0.0,
    "side_tree_course_mm": 0.0,
''','''    "side_tree_away": 0.0,
    "side_tree_arch": 0.0,
    "side_tree_eddy": 0.0,
    "side_tree_course_mm": 0.0,
'''),
('''    distances; from there on the turn fades by 1 - 3 t^2 + 2 t^3, t being the share of the
    way to the second, at which it is gone."""
    whole, gone = p["side_tree_away_mm"]
    far, angle = np.hypot(x, y), np.arctan2(y, x)
    t = np.clip((far - whole) / (gone - whole), 0.0, 1.0)
    angle = angle + p["side_tree_away"] * (1.0 - 3.0 * t**2 + 2.0 * t**3) * np.sin(
        2.0 * angle
    )
    return far * np.cos(angle), far * np.sin(angle)
''','''    distances; from there on the turn fades by 1 - 3 t^2 + 2 t^3, t being the share of the
    way to the second, at which it is gone. ``side_tree_arch`` sin 2a, between two distances of
    its own, is taken off."""
    far, angle = np.hypot(x, y), np.arctan2(y, x)
    turn = np.zeros(np.shape(far))
    for name, sign in (("away", 1.0), ("arch", -1.0)):
        whole, gone = p[f"side_tree_{name}_mm"]
        t = np.clip((far - whole) / (gone - whole), 0.0, 1.0)
        turn = turn + sign * p[f"side_tree_{name}"] * (1.0 - 3.0 * t**2 + 2.0 * t**3)
    angle = angle + turn * np.sin(2.0 * angle)
    return far * np.cos(angle), far * np.sin(angle)
'''),
('''    if p["side_tree_away"]:
        x, y = turned_by_the_text(x, y, p)
''','''    if p["side_tree_away"] or p["side_tree_arch"]:
        x, y = turned_by_the_text(x, y, p)
'''),
('''        p["side_tree_eddy_every"],
        p["side_tree_eddy_within"],
    )


def meander_of_the_defaults(''','''        p["side_tree_eddy_every"],
        p["side_tree_eddy_within"],
        p["side_tree_arch"],
        p["side_tree_arch_mm"],
    )


def meander_of_the_defaults('''),
('''        assert np.abs(off).max() < 1e-12
        assert (np.diff(angle) > 0.0).all() == in_order


''','''        assert np.abs(off).max() < 1e-12
        assert (np.diff(angle) > 0.0).all() == in_order


def test_the_drawn_vessels_arch_past_the_fovea(young_eye: Eye) -> None:
    """Near the fovea the map turns the drawn vessels the other way, by the text of the rule:
    what lies between the horizontal and the vertical comes nearer to the horizontal, by the
    whole of ``arch`` at 45 degrees out to the first of its two distances and by nothing from
    the second on, and as far from the fovea as it was. A straight vessel that runs towards the
    fovea leaves that course. With a turn away from the horizontal as well the two are added:
    the one takes off what the other gives."""
    state, nodes = young_eye
    of_eye, anat = Layers.of_state(state), nodes.attrs["anat"]
    draws = np.random.default_rng(9)
    x, y = draws.uniform(-3.0, 3.0, (2, 20_000))
    arches = dict(arch=0.45, arch_mm=(0.6, 1.8))
    both = dict(**arches, away=0.12, away_mm=(2.0, 3.6))
    far = np.hypot(x, y)
    for numbers in (arches, both):
        p = {**WINDING, **{f"side_tree_{name}": value for name, value in numbers.items()}}
        turns = meander_of(of_eye, anat, meander_um=0.0, **numbers)
        to_x, to_y = turns.moved(x, y)
        by_text = turned_by_the_text(x, y, p)
        assert to_x == pytest.approx(by_text[0], rel=0, abs=1e-14)
        assert to_y == pytest.approx(by_text[1], rel=0, abs=1e-14)
        assert np.hypot(to_x, to_y) == pytest.approx(far, rel=1e-14)
        inside = far < 0.99 * 1.0
        assert inside.sum() > 500 and (np.abs(to_y[inside]) <= np.abs(y[inside])).all()
    beyond = far >= 1.8
    alone = meander_of(of_eye, anat, meander_um=0.0, **arches).turned(x[beyond], y[beyond])
    assert alone[0] == pytest.approx(x[beyond], rel=0, abs=1e-14)
    # a spoke at 45 degrees, from 2 mm to 0.4 mm from the fovea: its near end has turned by the
    # whole of the arch and its far end by nothing
    spoke = np.linspace(0.4, 2.0, 81) * math.sqrt(0.5)
    to = meander_of(of_eye, anat, meander_um=0.0, **arches).turned(spoke, spoke)
    angle = np.arctan2(to[1], to[0])
    assert angle[0] == pytest.approx(math.pi / 4.0 - 0.45, abs=1e-12)
    assert angle[-1] == pytest.approx(math.pi / 4.0, abs=1e-12)
    assert (np.diff(angle) >= -1e-14).all()


'''),
('''    still = {"side_tree_away": 0.0}
    by_name = ''','''    still = {"side_tree_away": 0.0, "side_tree_arch": 0.0}
    by_name = '''),
('''# Other values for the 24 parameters of the rule and for the four of the stems.
''','''# Other values for the 26 parameters of the rule and for the four of the stems.
'''),
('''    "side_tree_away": 0.33,
    "side_tree_away_mm": (0.9, 5.2),
''','''    "side_tree_away": 0.33,
    "side_tree_away_mm": (0.9, 5.2),
    "side_tree_arch": 0.25,
    "side_tree_arch_mm": (0.4, 1.3),
'''),
('''        without_a_head, of_eye, {**still, "side_tree_away": 0.0, "side_tree_course_mm": 0.0}
    )
''','''        without_a_head,
        of_eye,
        {
            **still,
            "side_tree_away": 0.0,
            "side_tree_arch": 0.0,
            "side_tree_course_mm": 0.0,
        },
    )
'''),
('''    "eddies that turn by less than nothing": (
''','''    "an arch away from the horizontal": (
        {"side_tree_arch": -0.1},
        "'side_tree_arch' .* a turn from 0 radians up, like",
    ),
    "an arch that fades before it is whole": (
        {"side_tree_arch_mm": (1.6, 0.5)},
        "'side_tree_arch_mm' .* two distances from 0 mm up, the shorter first",
    ),
    "an arch that brings two places to one": (
        {"side_tree_arch": 0.6, "side_tree_away": 0.05},
        "'side_tree_arch' of the capillary beds is 0.6: with a turn of 0.05 radians the other "
        r"way \\('side_tree_away'\\) the drawn vessels are turned about the fovea by 0.55 "
        "radians at some distance from it. From 0.5 radians on the map of the drawn vessels",
    ),
    "an arch that fades over too narrow a ring": (
        {
            "side_tree_arch": 0.4,
            "side_tree_arch_mm": (1.0, 1.05),
            "side_tree_away": 0.0,
            "side_tree_eddy": 0.0,
        },
        r"'side_tree_arch_mm' of the capillary beds is \\(1.0, 1.05\\): a turn of 0.4 radians "
        r"\\('side_tree_arch'\\) that fades between these distances shears the tissue there by "
        r"6.35 mm a mm in the root mean square, and with the turn away .* by 6.35\\. With more "
        "than 2 drawn vessels, which are straight from row to row, come to cross others",
    ),
    "eddies that turn by less than nothing": (
'''),
('''        taken["side_tree_away"] = 0.0
        assert wiring.side_tree_numbers(taken) == bed_params.parameters(taken)
''','''        taken.update(side_tree_away=0.0, side_tree_arch=0.0)
        assert wiring.side_tree_numbers(taken) == bed_params.parameters(taken)
    # two turns that are each too great take each other off
    taken = {"side_tree_arch": 0.7, "side_tree_away": 0.3}
    assert wiring.side_tree_numbers(taken) == bed_params.parameters(taken)
'''),
('''    p, (whole, gone) = {"side_tree_away": away, "side_tree_away_mm": away_mm}, away_mm
''','''    p = {**WINDING, "side_tree_away": away, "side_tree_away_mm": away_mm}
    whole, gone = away_mm
'''),
('''        "side_tree_eddy_mm": 0.42,
        "side_tree_eddy_every": 0.84,
    }
    by_eddies = ''','''        "side_tree_eddy_mm": 0.42,
        "side_tree_eddy_every": 0.84,
        "side_tree_arch": 0.0,
    }
    by_eddies = '''),
])
print("written")
