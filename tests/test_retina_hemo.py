"""Blood flow where the answer is known.

The viscosity law is checked where it can be written out by hand, the conductance of a
tube against Poiseuille's law in SI units, and the sums along a tree on trees small
enough to add up by eye. The pressures of a network are checked on networks with a
closed form (a single tube, tubes in series and in parallel, a ladder of two rails, a
sheet of equal vessels) and then, on a random network that has every kind of part, by
the balance of what arrives and what leaves at every node.
"""

import ast
import math
import re
import warnings
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import pytest

from vivarium_eye_vessels.retina import hemo

NO_VESSELS = np.array([], dtype=np.int64)


def pressures(
    n_nodes: int,
    vessels: list[tuple[int, int, float]],
    inflow: dict[int, float],
    given: dict[int, float],
) -> tuple[np.ndarray, np.ndarray]:
    """``hemo.solve`` of a hand-made network: its vessels as (node, node, conductance),
    its inflows and its given pressures by node."""
    a, b, g = (np.array(column) for column in zip(*vessels))
    source = np.zeros(n_nodes)
    source[list(inflow)] = list(inflow.values())
    fixed = np.zeros(n_nodes, dtype=bool)
    fixed[list(given)] = True
    fixed_value = np.zeros(n_nodes)
    fixed_value[list(given)] = list(given.values())
    return hemo.solve(n_nodes, a, b, g.astype(float), source, fixed, fixed_value)


def leaving(n_nodes: int, a: np.ndarray, b: np.ndarray, flow: np.ndarray) -> np.ndarray:
    """What leaves every node through its vessels less what arrives through them, for
    flows counted from ``a`` to ``b``."""
    return np.bincount(a, weights=flow, minlength=n_nodes) - np.bincount(
        b, weights=flow, minlength=n_nodes
    )


#############
# Viscosity #
#############


def test_relative_viscosity_of_a_capillary() -> None:
    # the in vivo law of Pries and Secomb: 10.0 at 6 um and a haematocrit of 0.45
    assert hemo.relative_viscosity(np.array([6.0]), 0.45)[0] == pytest.approx(10.0, abs=0.1)


@pytest.mark.parametrize("diameter", [3.2, 4.0, 6.5, 11.0, 40.0, 150.0])
def test_plasma_alone_is_slowed_by_the_layer_on_the_wall_only(diameter: float) -> None:
    # without red cells the law leaves the factor of a lumen that is 1.1 um narrower
    expected = (diameter / (diameter - 1.1)) ** 2
    assert hemo.relative_viscosity(diameter, 0.0) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize("diameter", [3.2, 4.0, 6.0, 9.0, 20.0, 60.0, 300.0])
def test_viscosity_at_a_haematocrit_of_0_45_is_the_law_without_its_exponent(
    diameter: float,
) -> None:
    # at the haematocrit that the law refers to, the term of the haematocrit is 1
    at_045 = 6 * math.exp(-0.085 * diameter) + 3.2 - 2.44 * math.exp(-0.06 * diameter**0.645)
    wall_layer = (diameter / (diameter - 1.1)) ** 2
    expected = (1 + (at_045 - 1) * wall_layer) * wall_layer
    assert hemo.relative_viscosity(diameter, 0.45) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize("haematocrit", [0.2, 0.36, 0.42, 0.6])
@pytest.mark.parametrize("diameter", [5.0, 6.5, 8.0, 10.0, 15.0, 30.0])
def test_viscosity_is_the_law_written_out_for_one_vessel(
    diameter: float, haematocrit: float
) -> None:
    # the whole law as it was published. Its exponent is 1 in narrow vessels, changes
    # sign at 8 um, is lowest, -1.2, at 12 um and settles at -0.8 in wide vessels.
    narrow = 1 / (1 + 1e-11 * diameter**12)
    exponent = (0.8 + math.exp(-0.075 * diameter)) * (narrow - 1) + narrow
    by_haematocrit = ((1 - haematocrit) ** exponent - 1) / ((1 - 0.45) ** exponent - 1)
    at_045 = 6 * math.exp(-0.085 * diameter) + 3.2 - 2.44 * math.exp(-0.06 * diameter**0.645)
    wall_layer = (diameter / (diameter - 1.1)) ** 2
    expected = (1 + (at_045 - 1) * by_haematocrit * wall_layer) * wall_layer
    in_a_vessel = hemo.relative_viscosity(diameter, haematocrit)
    assert in_a_vessel == pytest.approx(expected, rel=1e-12)


# the lumen, um, at which the exponent of the law is 0
EXPONENT_PASSES_ZERO = 8.051829446724955


@pytest.mark.parametrize("haematocrit", [0.2, 0.36, 0.42])
def test_viscosity_keeps_its_digits_where_the_exponent_of_the_law_passes_zero(
    haematocrit: float,
) -> None:
    # With the exponent 0 the term of the haematocrit is 0 / 0, and next to it a ratio of
    # two differences that all but vanish. Its limit is log(1 - H) / log(1 - 0.45).
    diameter = EXPONENT_PASSES_ZERO
    narrow = 1 / (1 + 1e-11 * diameter**12)
    assert abs((0.8 + math.exp(-0.075 * diameter)) * (narrow - 1) + narrow) < 1e-14
    by_haematocrit = math.log(1 - haematocrit) / math.log(1 - 0.45)
    at_045 = 6 * math.exp(-0.085 * diameter) + 3.2 - 2.44 * math.exp(-0.06 * diameter**0.645)
    wall_layer = (diameter / (diameter - 1.1)) ** 2
    expected = (1 + (at_045 - 1) * by_haematocrit * wall_layer) * wall_layer

    # the five thousand numbers that a lumen can be on either side of that width
    step = np.spacing(diameter)
    nearest = hemo.relative_viscosity(diameter + step * np.arange(-5000, 5001), haematocrit)
    # and lumens up to a thousandth of a nanometre from it
    near = hemo.relative_viscosity(diameter + np.linspace(-1e-6, 1e-6, 20001), haematocrit)

    np.testing.assert_allclose(nearest, expected, rtol=1e-11)
    np.testing.assert_allclose(near, expected, rtol=1e-6)
    # the law is smooth there: no step from one lumen to the next but that of its slope
    assert np.abs(np.diff(near)).max() < 2e-10 * expected


def test_the_term_of_the_haematocrit() -> None:
    haematocrit = np.array([0.1, 0.36, 0.42, 0.45, 0.6])[:, None]
    log_plasma, log_reference = np.log(1 - haematocrit), math.log(1 - 0.45)

    # away from an exponent of 0 it is the term of the law with its powers written out
    exponent = np.array([-1.2, -0.8, -0.3, -0.01, 0.01, 0.2, 0.9, 1.0])
    written_out = ((1 - haematocrit) ** exponent - 1) / ((1 - 0.45) ** exponent - 1)
    term = hemo._haematocrit_term(exponent, haematocrit)
    np.testing.assert_allclose(term, written_out, rtol=1e-12)

    # near 0 it is its limit and the first step away from it
    exponent = np.array([-1e-6, -1e-9, -1e-12, -1e-15, 1e-300, 1e-15, 1e-12, 1e-9, 1e-6])
    limit = log_plasma / log_reference
    expanded = limit * (1 + exponent * (log_plasma - log_reference) / 2)
    term = hemo._haematocrit_term(exponent, haematocrit)
    np.testing.assert_allclose(term, expanded, rtol=1e-12)

    # at 0 it is its limit, and 1 at the haematocrit that the law refers to
    at_zero = hemo._haematocrit_term(np.array([0.0, -0.0]), haematocrit)
    np.testing.assert_allclose(at_zero, np.broadcast_to(limit, (5, 2)), rtol=1e-13)
    assert (hemo._haematocrit_term(np.linspace(-1.2, 1.0, 23), np.array(0.45)) == 1.0).all()


@pytest.mark.parametrize("haematocrit", [0.1, 0.2, 0.36, 0.42, 0.6])
def test_how_viscosity_follows_the_haematocrit(haematocrit: float) -> None:
    def share_of_cells(diameter: float) -> float:
        """What the red cells add at this haematocrit over what they add at 0.45."""
        wall_layer = (diameter / (diameter - 1.1)) ** 2
        at_045, here = hemo.relative_viscosity(diameter, np.array([0.45, haematocrit]))
        return float((here / wall_layer - 1) / (at_045 / wall_layer - 1))

    # in the narrowest vessels in proportion to the haematocrit (exponent 1)
    assert share_of_cells(3.2) == pytest.approx(haematocrit / 0.45, rel=1e-3)
    # in wide vessels by the power -0.8 of the share of plasma
    by_power = ((1 - haematocrit) ** -0.8 - 1) / ((1 - 0.45) ** -0.8 - 1)
    assert share_of_cells(300.0) == pytest.approx(by_power, rel=1e-6)


def test_viscosity_rises_with_the_haematocrit_at_every_width() -> None:
    haematocrit = np.linspace(0.0, 0.7, 36)[:, None]
    diameter = np.geomspace(3.2, 300.0, 60)[None, :]
    values = hemo.relative_viscosity(diameter, haematocrit)
    assert values.shape == (36, 60)
    assert (np.diff(values, axis=0) > 0).all()


def test_viscosity_is_lowest_at_some_tens_of_micrometres() -> None:
    # the shape of the law: steep in capillaries, a minimum, then a slow rise towards 3.2
    diameter = np.linspace(3.2, 400.0, 4000)
    values = hemo.relative_viscosity(diameter, 0.45)
    assert 40 < diameter[np.argmin(values)] < 60
    assert values.min() == pytest.approx(2.28, abs=0.01)
    assert (np.diff(values[diameter < 40]) < 0).all()
    assert (np.diff(values[diameter > 60]) > 0).all()
    # also where numpy raises for an exponential that is too small for a number, as it
    # does in a simulation
    with np.errstate(all="raise"):
        assert hemo.relative_viscosity(1e4, 0.45) == pytest.approx(3.2, abs=0.01)


def test_a_lumen_below_3_2_um_has_the_viscosity_of_3_2_um() -> None:
    # the formula has a pole at 1.1 um
    narrow = hemo.relative_viscosity(np.array([0.0, 0.5, 1.1, 2.0, 3.2]), 0.36)
    assert np.isfinite(narrow).all()
    assert (narrow == narrow[-1]).all()
    assert hemo.relative_viscosity(3.3, 0.36) < narrow[-1]


###############
# Conductance #
###############


def test_conductance_is_poiseuilles_law_in_mm_and_pascal() -> None:
    # plasma alone in a lumen of 11 um is (11 / 9.9)^2 = 100 / 81 times as viscous as
    # plasma. Poiseuille in SI units: pi r^4 / (8 mu l) is in m^3 per second per Pa, and
    # 1 m^3 is 1e9 mm^3.
    viscosity = 1.2e-3 * 100 / 81
    in_si = math.pi * 5.5e-6**4 / (8 * viscosity * 2.5e-4)
    conductance = hemo.conductance(np.array([0.0055]), np.array([0.25]), 0.0)
    assert conductance[0] == pytest.approx(in_si * 1e9, rel=1e-12)


def test_conductance_of_a_capillary_with_blood() -> None:
    # 6 um wide and 0.1 mm long at a haematocrit of 0.45: ten times the viscosity of
    # plasma, 12 mPa s
    expected = math.pi * 0.003**4 / (8 * 0.012 * 0.1)
    assert hemo.conductance(np.array([0.003]), np.array([0.1]), 0.45)[0] == pytest.approx(
        expected, rel=0.01
    )


def test_conductance_goes_with_one_over_the_length_and_over_the_viscosity_of_plasma() -> None:
    radius = np.array([0.002, 0.00325, 0.006, 0.05])
    length = np.array([0.01, 0.1, 0.3, 1.0])
    whole = hemo.conductance(radius, length, 0.36)
    twice_as_long = hemo.conductance(radius, 2 * length, 0.36)
    np.testing.assert_allclose(twice_as_long, whole / 2, rtol=1e-14)
    thicker = hemo.conductance(radius, length, 0.36, plasma=2 * hemo.PLASMA)
    np.testing.assert_allclose(thicker, whole / 2, rtol=1e-14)
    np.testing.assert_array_equal(hemo.conductance(radius, length, 0.36, hemo.PLASMA), whole)
    assert hemo.PLASMA == 1.2e-3


def test_conductance_takes_one_haematocrit_for_each_vessel() -> None:
    radius = np.array([0.03, 0.03, 0.00325, 0.00325])
    length = np.array([0.4, 0.4, 0.1, 0.1])
    mixed = hemo.conductance(radius, length, np.array([0.42, 0.36, 0.42, 0.36]))
    in_the_trees = hemo.conductance(radius, length, 0.42)
    in_the_beds = hemo.conductance(radius, length, 0.36)
    np.testing.assert_array_equal(mixed[[0, 2]], in_the_trees[[0, 2]])
    np.testing.assert_array_equal(mixed[[1, 3]], in_the_beds[[1, 3]])
    assert (in_the_beds > in_the_trees).all()


def test_a_wider_vessel_conducts_more() -> None:
    # also across 3.2 um, where the viscosity stops following the law, and across the
    # width at which blood is least viscous
    radius = np.geomspace(0.0005, 0.1, 400)
    conductance = hemo.conductance(radius, np.full(400, 0.1), 0.42)
    assert (np.diff(conductance) > 0).all()


def test_a_piece_without_length_has_a_finite_conductance() -> None:
    radius = np.full(3, 0.003)
    conductance = hemo.conductance(radius, np.array([0.0, 1e-9, 1e-6]), 0.36)
    assert np.isfinite(conductance).all()
    assert conductance[0] == conductance[1] == conductance[2]
    a_tenth_of_a_mm = float(hemo.conductance(0.003, 0.1, 0.36))
    assert conductance[2] == pytest.approx(1e5 * a_tenth_of_a_mm, rel=1e-12)


def test_a_mmhg_in_pascal() -> None:
    assert hemo.MMHG == pytest.approx(101325 / 760, rel=1e-5)


@pytest.mark.parametrize("report", ["ignore", "warn", "raise"])
def test_what_blood_cannot_have_is_refused_by_name(report: str) -> None:
    """A haematocrit in percent, a lumen below nothing, a length in the wrong direction
    and plasma without viscosity are refused in words, with the vessel that has them,
    whatever numpy has been told to do about numbers that are none."""
    share = "from 0 to below 1"
    with np.errstate(all=report):
        for haematocrit in (45.0, 1.0, 1.5, -0.2, float("nan"), float("inf")):
            with pytest.raises(
                ValueError, match=f"The haematocrit is {haematocrit}; .*{share}"
            ):
                hemo.relative_viscosity(6.5, haematocrit)
            with pytest.raises(
                ValueError, match=f"The haematocrit is {haematocrit}; .*{share}"
            ):
                hemo.conductance(0.00325, 0.2, haematocrit)
        with pytest.raises(ValueError, match=r"The haematocrit of vessel 2 is 36\.0; "):
            hemo.relative_viscosity(np.full(4, 6.5), np.array([0.42, 0.36, 36.0, 42.0]))
        for diameter in (-6.0, float("nan"), float("inf")):
            with pytest.raises(
                ValueError, match=f"The diameter of the lumen is {diameter}; .*um from 0 up"
            ):
                hemo.relative_viscosity(diameter, 0.45)
        with pytest.raises(ValueError, match=r"diameter of the lumen of vessel 1 is -8\.0; "):
            hemo.relative_viscosity(np.array([6.0, -8.0, -9.0]), 0.45)
        with pytest.raises(ValueError, match=r"The radius of the lumen is -0\.003; a radius"):
            hemo.conductance(-0.003, 0.1, 0.45)
        with pytest.raises(ValueError, match=r"The length is -0\.1; a length is a number"):
            hemo.conductance(0.003, -0.1, 0.45)
        with pytest.raises(ValueError, match="The radius of the lumen of vessel 2 is nan; "):
            hemo.conductance(np.array([0.003, 0.004, np.nan]), np.full(3, 0.1), 0.45)
        with pytest.raises(ValueError, match="The length of vessel 0 is inf; a length"):
            hemo.conductance(np.full(2, 0.003), np.array([np.inf, 0.1]), 0.45)
        for plasma in (0.0, -1.0, float("nan"), float("inf"), np.array([1.2e-3, 1.2e-3])):
            with pytest.raises(ValueError, match="viscosity of plasma is .*above 0, like"):
                hemo.conductance(0.003, 0.1, 0.45, plasma=plasma)
        # what is at the edge of what can be is taken: blood without cells, a vessel
        # without a lumen, a piece without length
        assert hemo.relative_viscosity(6.0, 0.0) == pytest.approx((6.0 / 4.9) ** 2)
        assert hemo.conductance(0.0, 0.1, 0.45) == 0.0
        assert hemo.conductance(0.003, 0.0, 0.0) > 0.0
        assert np.isfinite(hemo.relative_viscosity(0.0, 0.999999))


def test_blood_is_as_viscous_however_numpy_reports_errors() -> None:
    """The law holds an exponential that is too small for a number in wide vessels and
    a quotient of two differences that vanish near 8 um; neither is a matter of how
    numpy has been set."""
    diameter = np.r_[np.geomspace(0.5, 1e5, 400), 8.0518, 8.05178]
    haematocrit = np.linspace(0.0, 0.95, len(diameter))
    radius, length = diameter / 2000.0, np.linspace(0.0, 2.0, len(diameter))
    with np.errstate(all="ignore"):
        viscosity = hemo.relative_viscosity(diameter, haematocrit)
        conductance = hemo.conductance(radius, length, haematocrit)
    assert np.isfinite(viscosity).all() and np.isfinite(conductance).all()
    for report in ("warn", "raise"):
        with np.errstate(all=report), warnings.catch_warnings():
            warnings.simplefilter("error")
            before = np.geterr()
            np.testing.assert_array_equal(
                hemo.relative_viscosity(diameter, haematocrit), viscosity
            )
            np.testing.assert_array_equal(
                hemo.conductance(radius, length, haematocrit), conductance
            )
            assert np.geterr() == before


################
# Along a tree #
################


def test_path_sum_of_a_small_forest() -> None:
    #   0 - 1 - 2      4 - 5
    #        \
    #         3
    parent = np.array([-1, 0, 1, 1, -1, 4])
    # powers of two: a sum says which nodes went into it
    cost = np.array([1.0, 2.0, 4.0, 8.0, 16.0, 32.0])
    assert hemo.path_sum(parent, cost).tolist() == [1.0, 3.0, 7.0, 11.0, 16.0, 48.0]


@pytest.mark.parametrize(
    "length", [0, 1, 2, 3, 4, 5, 7, 8, 9, 63, 64, 65, 1023, 1024, 1025, 30000]
)
def test_path_sum_along_an_unbranched_vessel_of_any_length(length: int) -> None:
    cost = np.arange(1.0, length + 1)
    from_the_root = hemo.path_sum(np.arange(length) - 1, cost)
    np.testing.assert_array_equal(from_the_root, np.cumsum(cost))
    # the same vessel numbered from its tip: the root comes last
    toward_the_root = np.arange(1, length + 1)
    toward_the_root[-1:] = -1
    from_the_tip = hemo.path_sum(toward_the_root, cost)
    np.testing.assert_array_equal(from_the_tip, np.cumsum(cost[::-1])[::-1])


def test_path_sum_of_a_random_forest_is_the_walk_to_the_root() -> None:
    rng = np.random.default_rng(5)
    count = 3000
    parent = np.array([-1] + [int(rng.integers(0, node)) for node in range(1, count)])
    parent[rng.choice(count, 20, replace=False)] = -1
    # numbered so that a parent may come before or after its children
    number = rng.permutation(count)
    shuffled = np.empty(count, dtype=np.int64)
    shuffled[number] = np.where(parent >= 0, number[parent], -1)
    cost = rng.integers(1, 1000, count).astype(float)

    walked = np.empty(count)
    for node in range(count):
        walked[node] = 0.0
        at = node
        while at >= 0:
            walked[node] += cost[at]
            at = shuffled[at]

    assert (shuffled < 0).sum() == 21
    np.testing.assert_array_equal(hemo.path_sum(shuffled, cost), walked)


@pytest.mark.parametrize(
    "parent, lost",
    [([0], 0), ([1, 0, -1], 0), ([-1, 2, 3, 2, 0], 1), ([-1, 0, 1, 5, 3, 4], 3)],
)
def test_path_sum_refuses_parents_that_lead_round_in_a_circle(
    parent: list[int], lost: int
) -> None:
    with pytest.raises(ValueError, match=f"node {lost} never reach a root"):
        hemo.path_sum(np.array(parent), np.ones(len(parent)))


def test_path_sum_refuses_arrays_that_do_not_fit() -> None:
    with pytest.raises(ValueError, match="one cost per node: got 3 for 2 nodes"):
        hemo.path_sum(np.array([-1, 0]), np.ones(3))
    # the first number that is no node, and one far beyond
    for beyond in (2, 5):
        with pytest.raises(ValueError, match=f"parent of node 1 is {beyond}"):
            hemo.path_sum(np.array([-1, beyond]), np.ones(2))


@pytest.mark.parametrize("vessel", ["vein", "artery"])
def test_pressures_along_a_tree_by_its_sums_and_by_the_solve_agree(vessel: str) -> None:
    # The pressure along a tree follows from the flow of every segment by sums from the
    # root; the pressures of a bed come from the solve. On a tree both give the same.
    rng = np.random.default_rng(8)
    count = 400
    parent = np.array([-1] + [int(rng.integers(0, node)) for node in range(1, count)])
    # a vein collects blood at every node and an artery gives it off, mm^3 per second
    exchanged = rng.uniform(5e-6, 2e-5, count)
    exchanged[0] = 0.0
    carried = exchanged.copy()
    for node in range(count - 1, 0, -1):
        carried[parent[node]] += carried[node]
    # vessels are wider where they carry more: from 6 um at the twigs to 45 um
    radius = 0.0035 * (carried / 1e-5) ** (1 / 3)
    conductance = hemo.MMHG * hemo.conductance(radius, rng.uniform(0.02, 0.3, count), 0.42)
    fall = np.where(parent >= 0, carried / conductance, 0.0)
    at_the_disc, away_from_the_disc, inflow = {
        "vein": (18.0, 1.0, exchanged),
        "artery": (62.0, -1.0, -exchanged),
    }[vessel]
    by_sums = at_the_disc + away_from_the_disc * hemo.path_sum(parent, fall)

    by_solve, solved = hemo.solve(
        count,
        parent[1:],
        np.arange(1, count),
        conductance[1:],
        inflow,
        np.arange(count) == 0,
        np.full(count, at_the_disc),
    )

    assert solved.all()
    assert by_sums[0] == at_the_disc
    # some mmHg from the disc to the farthest twig, upward in a vein, downward in an artery
    change = away_from_the_disc * (by_sums[1:] - at_the_disc)
    assert (change > 0).all() and 5.0 < change.max() < 15.0
    np.testing.assert_allclose(by_solve, by_sums, rtol=1e-9)


#############################
# One tube, a row, a bundle #
#############################


def test_a_tube_between_two_given_pressures() -> None:
    pressure, solved = pressures(2, [(0, 1, 2.5)], {}, {0: 30.0, 1: 22.0})
    assert pressure.tolist() == [30.0, 22.0]
    assert solved.tolist() == [True, True]


def test_a_tube_with_a_given_inflow() -> None:
    # what enters at node 0 leaves at node 1, and takes flow / conductance of pressure
    pressure, solved = pressures(2, [(0, 1, 2.5)], {0: 5.0}, {1: 22.0})
    assert pressure.tolist() == pytest.approx([24.0, 22.0], rel=1e-14)
    assert solved.tolist() == [True, True]
    # blood taken out at node 0 comes from node 1, whichever way the tube is written
    for tube in [(0, 1, 2.5), (1, 0, 2.5)]:
        pressure, _ = pressures(2, [tube], {0: -5.0}, {1: 22.0})
        assert pressure.tolist() == pytest.approx([20.0, 22.0], rel=1e-14)


def test_a_capillary_in_millimetres_of_mercury() -> None:
    # 6.5 um wide, 0.2 mm long, 20 pL per second at a haematocrit of 0.36, into a venule
    # at 18 mmHg. Poiseuille in SI units: the fall is 8 mu l q / (pi r^4), in Pa.
    conductance = hemo.MMHG * hemo.conductance(np.array([0.00325]), np.array([0.2]), 0.36)
    pressure, _ = hemo.solve(
        2,
        np.array([0]),
        np.array([1]),
        conductance,
        np.array([20e-6, 0.0]),
        np.array([False, True]),
        np.array([0.0, 18.0]),
    )
    viscosity = 1.2e-3 * float(hemo.relative_viscosity(6.5, 0.36))
    fall = 8 * viscosity * 2e-4 * 20e-15 / (math.pi * 3.25e-6**4)
    assert pressure[0] - 18.0 == pytest.approx(fall / 133.322, rel=1e-10)
    assert 5.0 < pressure[0] - 18.0 < 8.0


def test_tubes_in_series() -> None:
    row = [(0, 1, 2.0), (1, 2, 5.0), (2, 3, 10.0)]
    # a given flow of 3 takes 3 / conductance of pressure in every tube
    pressure, solved = pressures(4, row, {0: 3.0}, {3: 7.0})
    assert pressure.tolist() == pytest.approx([9.4, 7.9, 7.3, 7.0], rel=1e-14)
    assert solved.all()
    # between given pressures the row conducts 1 / (1/2 + 1/5 + 1/10) = 1.25 and carries 10
    pressure, _ = pressures(4, row, {}, {0: 10.0, 3: 2.0})
    assert pressure.tolist() == pytest.approx([10.0, 5.0, 3.0, 2.0], rel=1e-14)


def test_tubes_in_parallel() -> None:
    # three tubes between the same two nodes, one written the other way round, conduct
    # as one tube of the sum
    bundle = [(0, 1, 1.0), (1, 0, 2.0), (0, 1, 4.0)]
    pressure, solved = pressures(2, bundle, {0: 14.0}, {1: 5.0})
    assert pressure.tolist() == pytest.approx([7.0, 5.0], rel=1e-14)
    assert solved.all()


def test_a_vessel_in_pieces_is_one_conductance() -> None:
    # A vessel of five pieces between two junctions, beside a vessel in one piece. The
    # junctions alone can be solved for, with the reciprocal of the summed reciprocals
    # as the conductance of the vessel; a node inside the vessel then has its pressure
    # by its share of the resistance.
    lengths = np.array([0.01, 0.004, 0.01, 0.0075, 0.0031])
    pieces = hemo.MMHG * hemo.conductance(np.full(5, 0.0032), lengths, 0.36)
    direct = float(hemo.MMHG * hemo.conductance(0.0045, 0.05, 0.36))
    inflow, at_the_drain = 4e-5, 20.0

    as_one = 1.0 / (1.0 / pieces).sum()
    whole = hemo.MMHG * hemo.conductance(0.0032, lengths.sum(), 0.36)
    assert as_one == pytest.approx(float(whole), rel=1e-12)
    junctions, _ = pressures(
        2, [(0, 1, direct), (0, 1, as_one)], {0: inflow}, {1: at_the_drain}
    )
    assert junctions[0] == pytest.approx(at_the_drain + inflow / (direct + as_one), rel=1e-12)

    # nodes 2 to 5 lie inside the vessel, in its order from node 0 to node 1
    chain = [0, 2, 3, 4, 5, 1]
    vessels = [(0, 1, direct)] + [
        (chain[piece], chain[piece + 1], float(pieces[piece])) for piece in range(5)
    ]
    pressure, solved = pressures(6, vessels, {0: inflow}, {1: at_the_drain})
    share = np.cumsum(1.0 / pieces) / (1.0 / pieces).sum()
    inside = junctions[0] - (junctions[0] - at_the_drain) * share[:4]

    assert solved.all()
    np.testing.assert_allclose(pressure[:2], junctions, rtol=1e-12)
    np.testing.assert_allclose(pressure[2:], inside, rtol=1e-12)
    # the flow is the same in all pieces of the vessel
    through = pieces * -np.diff(pressure[chain])
    np.testing.assert_allclose(through, as_one * (junctions[0] - at_the_drain), rtol=1e-9)


############
# A ladder #
############


class Ladder(NamedTuple):
    """An artery and a vein side by side with ``spans`` + 1 rungs between them.

    The artery runs through the nodes 0 to ``spans`` and the vein through the nodes
    ``spans`` + 1 to 2 ``spans`` + 1; rung k joins node k of the artery to node k of the
    vein. Every span of the artery has the conductance ``along_artery``, every span of
    the vein ``along_vein`` and every rung ``across``. Blood enters at node 0 and leaves
    at the head of the vein, the node beside it.

    In closed form: the pressure across rung k, d(k), obeys d(k - 1) - 2 d(k) + d(k + 1)
    = rho d(k) with rho = across (1 / along_artery + 1 / along_vein), and beyond the last
    rung there is nothing, so d(k) = d(0) cosh((spans + 1/2 - k) theta) / cosh((spans +
    1/2) theta) with cosh(theta) = 1 + rho / 2. What runs out in the artery between two
    rungs comes back in the vein between them, so along_artery times the pressure of the
    artery plus along_vein times that of the vein is the same at every rung.
    """

    spans: int
    along_artery: float
    along_vein: float
    across: float

    @property
    def n_nodes(self) -> int:
        return 2 * self.spans + 2

    @property
    def vein_head(self) -> int:
        return self.spans + 1

    @property
    def theta(self) -> float:
        rho = self.across * (1 / self.along_artery + 1 / self.along_vein)
        return math.acosh(1 + rho / 2)

    def vessels(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The spans of the artery, the spans of the vein and the rungs: a, b and g."""
        span = np.arange(self.spans)
        rung = np.arange(self.spans + 1)
        a = np.r_[span, self.vein_head + span, rung]
        b = np.r_[span + 1, self.vein_head + span + 1, self.vein_head + rung]
        g = np.r_[
            np.full(self.spans, self.along_artery),
            np.full(self.spans, self.along_vein),
            np.full(self.spans + 1, self.across),
        ]
        return a, b, g

    def across_rungs(self, across_the_head: float) -> np.ndarray:
        """The pressure across every rung, given that across the first."""
        rung = np.arange(self.spans + 1)
        reach = (self.spans + 0.5) * self.theta
        return across_the_head * np.cosh(reach - rung * self.theta) / math.cosh(reach)

    def pressures(self, across_the_head: float, at_the_vein_head: float) -> np.ndarray:
        """The pressure at every node, those of the artery first."""
        across_rung = self.across_rungs(across_the_head)
        both = self.along_artery + self.along_vein
        level = at_the_vein_head + across_the_head * self.along_artery / both
        return np.r_[
            level + across_rung * self.along_vein / both,
            level - across_rung * self.along_artery / both,
        ]

    def conductance(self) -> float:
        """What the ladder carries for each unit of pressure across its first rung: the
        sum of what its rungs carry."""
        through_all = math.sinh((self.spans + 1) * self.theta)
        return (
            self.across
            * through_all
            / (2 * math.sinh(self.theta / 2) * math.cosh((self.spans + 0.5) * self.theta))
        )

    def in_rungs(self, pressure: np.ndarray) -> np.ndarray:
        """What every rung carries from the artery to the vein at these pressures."""
        return self.across * (pressure[: self.vein_head] - pressure[self.vein_head :])


# from rungs that hardly load the rails to rungs that short them at the head
LADDERS = [
    Ladder(spans=1, along_artery=1.0, along_vein=1.0, across=1.0),
    Ladder(spans=3, along_artery=1.0, along_vein=100.0, across=0.5),
    Ladder(spans=12, along_artery=5.0, along_vein=3.0, across=0.4),
    Ladder(spans=40, along_artery=2.0, along_vein=7.0, across=0.01),
    Ladder(spans=25, along_artery=0.3, along_vein=0.2, across=6.0),
]


def test_the_smallest_ladder_by_hand() -> None:
    # two rungs of conductance 1 between rails of conductance 1: beside the first rung
    # lies a row of three tubes, 1 / 3 together, so 3 units of flow take 3 / (1 + 1 / 3)
    # of pressure, and a quarter of them goes round by the second rung
    small = LADDERS[0]
    assert small.conductance() == pytest.approx(4 / 3, rel=1e-14)
    np.testing.assert_allclose(small.across_rungs(2.25), [2.25, 0.75], rtol=1e-14)
    np.testing.assert_allclose(small.pressures(2.25, 20.0), [22.25, 21.5, 20.0, 20.75])


@pytest.mark.parametrize("rails", LADDERS)
def test_a_ladder_between_two_given_pressures(rails: Ladder) -> None:
    a, b, g = rails.vessels()
    heads = np.array([0, rails.vein_head])
    fixed = np.zeros(rails.n_nodes, dtype=bool)
    fixed[heads] = True
    fixed_value = np.zeros(rails.n_nodes)
    fixed_value[heads] = 40.0, 20.0

    pressure, solved = hemo.solve(
        rails.n_nodes, a, b, g, np.zeros(rails.n_nodes), fixed, fixed_value
    )

    assert solved.all()
    assert pressure[heads].tolist() == [40.0, 20.0]
    np.testing.assert_allclose(pressure, rails.pressures(20.0, 20.0), rtol=1e-10)
    carried = rails.in_rungs(pressure).sum()
    assert carried == pytest.approx(20.0 * rails.conductance(), rel=1e-9)


@pytest.mark.parametrize("rails", LADDERS)
def test_a_ladder_fed_with_a_given_flow(rails: Ladder) -> None:
    # the conditions of a bed: the inflow is given where the artery enters, the pressure
    # where the vein leaves
    a, b, g = rails.vessels()
    inflow = 3.0
    source = np.zeros(rails.n_nodes)
    source[0] = inflow
    fixed = np.arange(rails.n_nodes) == rails.vein_head

    pressure, solved = hemo.solve(
        rails.n_nodes, a, b, g, source, fixed, np.full(rails.n_nodes, 20.0)
    )

    across_the_head = inflow / rails.conductance()
    assert solved.all()
    np.testing.assert_allclose(pressure, rails.pressures(across_the_head, 20.0), rtol=1e-10)
    # every rung carries blood to the vein, the first most. The solve gives each what
    # the closed form gives it, down to what the pressures of its two ends can tell apart.
    expected = rails.across * rails.across_rungs(across_the_head)
    assert expected[-1] > 0 and (np.diff(expected) < 0).all()
    in_rungs = rails.in_rungs(pressure)
    np.testing.assert_allclose(in_rungs, expected, rtol=1e-8, atol=1e-11 * inflow)
    assert in_rungs.sum() == pytest.approx(inflow, rel=1e-9)


def test_capillaries_between_an_arteriole_and_a_venule() -> None:
    # the ladder in the units of a bed: mm, mm^3 per second and mmHg. Sixteen capillaries
    # of 6.5 um and 0.25 mm, 0.05 mm apart, between an arteriole of 10 um and a venule of
    # 12 um; 20 pL per second for each capillary enter, and the venule leaves at 20 mmHg.
    along_artery, along_vein, across = (
        float(hemo.MMHG * hemo.conductance(radius, length, 0.36))
        for radius, length in ((0.005, 0.05), (0.006, 0.05), (0.00325, 0.25))
    )
    bed = Ladder(15, along_artery, along_vein, across)
    a, b, g = bed.vessels()
    inflow = 16 * 20e-6
    source = np.zeros(bed.n_nodes)
    source[0] = inflow
    fixed = np.arange(bed.n_nodes) == bed.vein_head

    pressure, solved = hemo.solve(
        bed.n_nodes, a, b, g, source, fixed, np.full(bed.n_nodes, 20.0)
    )

    across_the_head = inflow / bed.conductance()
    assert solved.all()
    np.testing.assert_allclose(pressure, bed.pressures(across_the_head, 20.0), rtol=1e-10)
    in_capillaries = bed.in_rungs(pressure)
    np.testing.assert_allclose(
        in_capillaries, across * bed.across_rungs(across_the_head), rtol=1e-8
    )
    assert in_capillaries.sum() == pytest.approx(inflow, rel=1e-9)
    # the pressures of a capillary bed, and capillaries that share the blood unevenly
    assert 5.0 < across_the_head < 30.0
    assert in_capillaries[0] > 20e-6 > in_capillaries[-1] > 0


###########
# A sheet #
###########


def test_a_sheet_of_equal_vessels_has_an_even_gradient() -> None:
    # a square mesh between a column of nodes at 40 and a column at 20: the pressure
    # falls evenly from column to column, and the vessels along a column carry nothing
    columns, rows, each = 80, 50, 0.7
    number = np.arange(columns * rows).reshape(columns, rows)
    a = np.r_[number[:-1].ravel(), number[:, :-1].ravel()]
    b = np.r_[number[1:].ravel(), number[:, 1:].ravel()]
    g = np.full(len(a), each)
    column = np.repeat(np.arange(columns), rows)
    fixed = (column == 0) | (column == columns - 1)
    fixed_value = np.where(column == 0, 40.0, 20.0)

    pressure, solved = hemo.solve(
        columns * rows, a, b, g, np.zeros(columns * rows), fixed, fixed_value
    )

    assert solved.all()
    np.testing.assert_allclose(pressure, 40.0 - 20.0 * column / (columns - 1), rtol=1e-10)
    flow = g * (pressure[a] - pressure[b])
    along_the_fall = column[a] != column[b]
    np.testing.assert_allclose(flow[along_the_fall], each * 20.0 / (columns - 1), rtol=1e-8)
    np.testing.assert_allclose(flow[~along_the_fall], 0.0, atol=1e-10)


####################
# A random network #
####################


class Network(NamedTuple):
    """A network as ``hemo.solve`` takes it, and for every node the part it lies in."""

    n_nodes: int
    a: np.ndarray
    b: np.ndarray
    g: np.ndarray
    source: np.ndarray
    fixed: np.ndarray
    fixed_value: np.ndarray
    part: np.ndarray

    def solve(self) -> tuple[np.ndarray, np.ndarray]:
        return hemo.solve(
            self.n_nodes, self.a, self.b, self.g, self.source, self.fixed, self.fixed_value
        )


# the parts of the random network: how many nodes, and how many of given pressure
DRAINED = {"first": (250, 6), "second": (150, 3)}
FLOATING, BEHIND_CLOSED_VESSELS, UNTOUCHED = 60, 40, 20


def joined(
    rng: np.random.Generator, nodes: np.ndarray, more: int
) -> tuple[np.ndarray, np.ndarray]:
    """Vessels that make one part of ``nodes``: from every node to a node before it, and
    ``more`` between nodes taken at random, among them some from a node to itself and
    some beside a vessel that is there already."""
    before = np.array([rng.integers(0, place) for place in range(1, len(nodes))])
    one_end = np.r_[np.arange(1, len(nodes)), rng.integers(0, len(nodes), more)]
    other_end = np.r_[before, rng.integers(0, len(nodes), more)]
    return nodes[one_end], nodes[other_end]


@pytest.fixture(scope="module")
def random_network() -> Network:
    """Two parts that each hold nodes of given pressure, a part that holds none, a part
    whose only vessels to the rest have no conductance, and nodes without a vessel, two
    of them of given pressure. Every other node takes blood in or gives it off. Nodes
    and vessels are numbered at random."""
    rng = np.random.default_rng(20261203)
    sizes = {name: size for name, (size, _) in DRAINED.items()} | {
        "floating": FLOATING,
        "behind closed vessels": BEHIND_CLOSED_VESSELS,
        "untouched": UNTOUCHED,
    }
    n_nodes = sum(sizes.values())
    part = np.repeat(list(sizes), list(sizes.values()))
    nodes = {name: np.flatnonzero(part == name) for name in sizes}

    with_vessels = [name for name in sizes if name != "untouched"]
    ends = [joined(rng, nodes[name], sizes[name] + 50) for name in with_vessels]
    a, b = (np.concatenate(side) for side in zip(*ends))
    g = np.exp(rng.uniform(np.log(0.1), np.log(10.0), len(a)))
    closed = (rng.choice(nodes["first"], 5), rng.choice(nodes["behind closed vessels"], 5))
    a, b, g = np.r_[a, closed[0]], np.r_[b, closed[1]], np.r_[g, np.zeros(5)]

    fixed = np.zeros(n_nodes, dtype=bool)
    for name, (_, held) in DRAINED.items():
        fixed[rng.choice(nodes[name], held, replace=False)] = True
    fixed[nodes["untouched"][:2]] = True
    fixed_value = np.where(fixed, rng.uniform(15.0, 25.0, n_nodes), 0.0)
    exchanged = rng.choice([-1.0, 1.0], n_nodes) * rng.uniform(0.1, 1.0, n_nodes)
    source = np.where(fixed, 0.0, exchanged)

    number = rng.permutation(n_nodes)
    order = rng.permutation(len(a))
    turned = rng.random(len(a)) < 0.5
    a, b = number[a][order], number[b][order]
    a, b = np.where(turned, b, a), np.where(turned, a, b)
    back = np.argsort(number)
    return Network(
        n_nodes, a, b, g[order], source[back], fixed[back], fixed_value[back], part[back]
    )


def test_the_random_network_has_every_kind_of_vessel(random_network: Network) -> None:
    net = random_network
    pairs = np.sort(np.c_[net.a, net.b], axis=1)
    assert (net.a == net.b).sum() >= 3
    assert len(np.unique(pairs, axis=0)) < len(pairs)
    assert (net.g == 0).sum() == 5
    assert np.bincount(np.r_[net.a, net.b], minlength=net.n_nodes).max() >= 8
    assert net.g.max() / net.g[net.g > 0].min() > 50


def test_a_random_network_is_solved_where_a_given_pressure_can_be_reached(
    random_network: Network,
) -> None:
    net = random_network
    pressure, solved = net.solve()

    drained = np.isin(net.part, list(DRAINED))
    np.testing.assert_array_equal(solved, drained)
    assert np.isfinite(pressure[drained]).all()
    np.testing.assert_array_equal(pressure[net.fixed], net.fixed_value[net.fixed])
    # no number where none follows from what is given
    lone = (net.part == "untouched") & net.fixed
    assert np.isnan(pressure[~drained & ~lone]).all()
    assert (~drained & ~lone).sum() == FLOATING + BEHIND_CLOSED_VESSELS + UNTOUCHED - 2


def test_inflow_and_outflow_balance_at_every_node_of_a_random_network(
    random_network: Network,
) -> None:
    net = random_network
    pressure, solved = net.solve()
    carries = solved[net.a] & (net.g > 0)
    a, b = net.a[carries], net.b[carries]
    flow = net.g[carries] * (pressure[a] - pressure[b])
    assert np.isfinite(flow).all()

    surplus = leaving(net.n_nodes, a, b, flow)
    through_vessels = np.bincount(
        np.r_[a, b], weights=np.abs(np.r_[flow, flow]), minlength=net.n_nodes
    )
    passing = (through_vessels + np.abs(net.source)) / 2
    free = solved & ~net.fixed
    assert free.sum() == sum(size - held for size, held in DRAINED.values())
    # what leaves a node through its vessels is what it takes in from outside
    assert passing[free].min() >= 0.1
    assert (np.abs(surplus - net.source)[free] <= 1e-9 * passing[free]).all()
    # and in each part the nodes of given pressure take up what the others let in
    for name in DRAINED:
        here = net.part == name
        assert surplus[here & net.fixed].sum() == pytest.approx(
            -net.source[here & free].sum(), rel=1e-9
        )


@pytest.mark.parametrize("name", list(DRAINED))
def test_the_pressures_of_a_random_network_are_those_of_a_dense_solve(
    random_network: Network, name: str
) -> None:
    net = random_network
    here = np.flatnonzero(net.part == name)
    place = np.full(net.n_nodes, -1)
    place[here] = np.arange(len(here))
    inside = (place[net.a] >= 0) & (place[net.b] >= 0)
    balance = np.zeros((len(here), len(here)))
    for one, other, conductance in zip(
        place[net.a[inside]], place[net.b[inside]], net.g[inside]
    ):
        balance[one, one] += conductance
        balance[other, other] += conductance
        balance[one, other] -= conductance
        balance[other, one] -= conductance
    held = net.fixed[here]
    given = net.fixed_value[here][held]
    expected = np.empty(len(here))
    expected[held] = given
    expected[~held] = np.linalg.solve(
        balance[np.ix_(~held, ~held)],
        net.source[here][~held] - balance[np.ix_(~held, held)] @ given,
    )

    pressure, _ = net.solve()

    np.testing.assert_allclose(pressure[here], expected, rtol=1e-9)


def test_the_pressures_do_not_depend_on_the_numbering(random_network: Network) -> None:
    net = random_network
    rng = np.random.default_rng(3)
    number = rng.permutation(net.n_nodes)
    order = rng.permutation(len(net.a))
    back = np.argsort(number)
    renumbered = Network(
        net.n_nodes,
        number[net.b][order],
        number[net.a][order],
        net.g[order],
        net.source[back],
        net.fixed[back],
        net.fixed_value[back],
        net.part[back],
    )

    pressure, solved = net.solve()
    again, solved_again = renumbered.solve()

    np.testing.assert_array_equal(solved_again[number], solved)
    np.testing.assert_allclose(again[number], pressure, rtol=1e-9, equal_nan=True)


def test_solve_gives_the_same_bits_again_and_leaves_its_arrays_alone(
    random_network: Network,
) -> None:
    net = random_network
    before = [np.array(values) for values in net[1:]]

    first = net.solve()
    second = net.solve()

    for one, other in zip(first, second):
        np.testing.assert_array_equal(one, other)
    for values, kept in zip(net[1:], before):
        np.testing.assert_array_equal(values, kept)
    assert first[0].dtype == np.float64 and first[1].dtype == np.bool_


######################################
# Parts that the givens do not reach #
######################################


@pytest.mark.parametrize("taken_out", [6.0, 0.0])
def test_a_part_without_a_given_pressure_is_not_solved(taken_out: float) -> None:
    # two rows of tubes that take in the same blood; only the first has a node of given
    # pressure. Whether the blood of the second is taken out again or has nowhere to go:
    # no pressure follows for it.
    rows = [(0, 1, 2.0), (1, 2, 4.0), (3, 4, 1.0), (4, 5, 3.0)]
    pressure, solved = pressures(6, rows, {0: 6.0, 3: 6.0, 5: -taken_out}, {2: 10.0})

    assert solved.tolist() == [True, True, True, False, False, False]
    assert np.isnan(pressure[3:]).all()
    assert pressure[:3].tolist() == pytest.approx([14.5, 11.5, 10.0], rel=1e-14)
    # the first row is solved as if the second were not there
    alone, _ = pressures(3, rows[:2], {0: 6.0}, {2: 10.0})
    np.testing.assert_array_equal(pressure[:3], alone)


def test_a_network_without_any_given_pressure_is_not_solved() -> None:
    pressure, solved = pressures(3, [(0, 1, 2.0), (1, 2, 4.0)], {0: 1.0, 2: -1.0}, {})
    assert not solved.any()
    assert np.isnan(pressure).all()


def test_a_node_without_a_vessel_is_not_solved() -> None:
    pressure, solved = pressures(4, [(0, 1, 2.0)], {1: 3.0, 2: 1.0}, {0: 10.0, 3: 55.0})
    assert solved.tolist() == [True, True, False, False]
    assert pressure[:2].tolist() == pytest.approx([10.0, 11.5], rel=1e-14)
    assert np.isnan(pressure[2])
    # a given pressure stays what it is
    assert pressure[3] == 55.0


def test_a_vessel_without_conductance_joins_nothing() -> None:
    # nodes 2 and 3 reach the given pressure only through a vessel that lets nothing pass
    vessels = [(0, 1, 1.0), (1, 2, 0.0), (2, 3, 1.0)]
    pressure, solved = pressures(4, vessels, {1: 2.0, 3: 1.0}, {0: 5.0})
    assert solved.tolist() == [True, True, False, False]
    assert pressure[:2].tolist() == pytest.approx([5.0, 7.0], rel=1e-14)
    assert np.isnan(pressure[2:]).all()
    # and a node that has no other vessel is a node without a vessel
    pressure, solved = pressures(3, [(0, 1, 1.0), (1, 2, 0.0)], {1: 2.0}, {0: 5.0})
    assert solved.tolist() == [True, True, False]
    assert np.isnan(pressure[2])


def test_a_vessel_from_a_node_to_itself_carries_nothing() -> None:
    with_a_loop = pressures(3, [(0, 1, 1.0), (1, 1, 5.0), (1, 2, 2.0)], {2: 3.0}, {0: 7.0})
    without = pressures(3, [(0, 1, 1.0), (1, 2, 2.0)], {2: 3.0}, {0: 7.0})
    assert without[0].tolist() == pytest.approx([7.0, 10.0, 11.5], rel=1e-14)
    np.testing.assert_array_equal(with_a_loop[0], without[0])
    np.testing.assert_array_equal(with_a_loop[1], without[1])
    # it does not touch its node either
    pressure, solved = pressures(2, [(0, 0, 1.0), (1, 1, 1.0)], {1: 1.0}, {0: 7.0})
    assert solved.tolist() == [False, False]
    assert pressure[0] == 7.0 and np.isnan(pressure[1])


def test_networks_without_vessels_or_without_nodes() -> None:
    no_conductance = np.array([])
    pressure, solved = hemo.solve(
        3,
        NO_VESSELS,
        NO_VESSELS,
        no_conductance,
        np.array([0.0, 1.0, 0.0]),
        np.array([True, False, False]),
        np.array([4.0, 0.0, 0.0]),
    )
    assert not solved.any()
    assert pressure[0] == 4.0 and np.isnan(pressure[1:]).all()

    nothing = np.array([])
    pressure, solved = hemo.solve(
        0, NO_VESSELS, NO_VESSELS, no_conductance, nothing, nothing.astype(bool), nothing
    )
    assert pressure.shape == solved.shape == (0,)


################################
# What the solve does not take #
################################


def small_network() -> dict[str, Any]:
    """Two tubes in a row, a pressure given at one end and an inflow at the other."""
    return dict(
        n_nodes=3,
        a=np.array([0, 1]),
        b=np.array([1, 2]),
        g=np.array([1.0, 2.0]),
        source=np.array([0.0, 0.0, 3.0]),
        fixed=np.array([True, False, False]),
        fixed_value=np.array([7.0, 0.0, 0.0]),
    )


def test_the_small_network_is_solved() -> None:
    pressure, solved = hemo.solve(**small_network())
    assert pressure.tolist() == pytest.approx([7.0, 10.0, 11.5], rel=1e-14)
    assert solved.all()


@pytest.mark.parametrize(
    "change, message",
    [
        (dict(a=np.array([0, -1])), "ends at node -1, and the network has the nodes 0 to 2"),
        (dict(b=np.array([1, 3])), "ends at node 3, and the network has the nodes 0 to 2"),
        (dict(g=np.array([1.0, -2.0])), "conductance of vessel 1 is -2.0"),
        (dict(g=np.array([np.nan, 2.0])), "conductance of vessel 0 is nan"),
        (dict(g=np.array([1.0, np.inf])), "conductance of vessel 1 is inf"),
        (dict(g=np.array([1.0])), "three flat arrays of one length"),
        (
            dict(a=np.array([[0, 1]]), b=np.array([[1, 2]]), g=np.ones((1, 2))),
            "three flat arrays",
        ),
        (dict(source=np.zeros(2)), "one value per node; got the shapes {'source': (2,)}"),
        (dict(fixed=np.array([True, False])), "one value per node; got the shapes {'fixed'"),
        (dict(fixed_value=np.zeros(4)), "one value per node; got the shapes {'fixed_value'"),
        (dict(source=np.array([0.0, np.nan, 3.0])), "inflow given at node 1 is nan"),
        (dict(source=np.array([0.0, 0.0, np.inf])), "inflow given at node 2 is inf"),
        (dict(fixed_value=np.array([np.nan, 0.0, 0.0])), "pressure given at node 0 is nan"),
    ],
)
def test_solve_refuses_what_has_no_answer(change: dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=re.escape(message)):
        hemo.solve(**{**small_network(), **change})


def test_a_number_that_is_not_needed_may_be_missing() -> None:
    # no inflow is read at a node of given pressure or at a node that is not solved, and
    # no pressure at a node where none is given
    net = small_network() | dict(
        n_nodes=5,
        source=np.array([np.nan, 0.0, 3.0, np.nan, np.nan]),
        fixed=np.array([True, False, False, False, True]),
        fixed_value=np.array([7.0, np.nan, np.nan, np.nan, np.nan]),
    )
    pressure, solved = hemo.solve(**net)
    assert pressure[:3].tolist() == pytest.approx([7.0, 10.0, 11.5], rel=1e-14)
    assert np.isnan(pressure[3:]).all()
    assert solved.tolist() == [True, True, True, False, False]


def test_solve_takes_lists_and_whole_numbers() -> None:
    pressure, solved = hemo.solve(3, [0, 1], [1, 2], [1, 2], [0, 0, 3], [1, 0, 0], [7, 0, 0])
    assert pressure.tolist() == pytest.approx([7.0, 10.0, 11.5], rel=1e-14)
    assert solved.all()


def test_solve_refuses_conductances_too_far_apart_to_add() -> None:
    # beside a conductance of 1 one of 1e-300 is lost in the sum of a node, and with it
    # the only way to the given pressure
    with pytest.raises(ValueError, match="cannot be computed"):
        pressures(3, [(0, 1, 1e-300), (1, 2, 1.0)], {2: 1.0}, {0: 5.0})


##############
# The module #
##############


def test_hemo_stands_alone_and_draws_no_random_number() -> None:
    # hemo knows nothing of the retina: it imports no other module of the package
    tree = ast.parse(Path(hemo.__file__).read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "hemo imports from its own package"
            imported.add((node.module or "").split(".")[0])
    assert {"numpy", "scipy"} <= imported
    assert not imported & {"vivarium_eye_vessels", "vivarium", "random"}
    names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not names & {"random", "default_rng", "RandomState", "Generator", "seed"}


def test_hemo_leaves_the_generator_of_numpy_alone(random_network: Network) -> None:
    before = np.random.get_state()

    hemo.relative_viscosity(np.array([6.0, 20.0]), 0.42)
    hemo.conductance(np.array([0.003, 0.01]), np.array([0.1, 0.2]), 0.36)
    hemo.path_sum(np.array([-1, 0, 1]), np.ones(3))
    random_network.solve()

    after = np.random.get_state()
    assert before[0] == after[0] and before[2:] == after[2:]
    np.testing.assert_array_equal(before[1], after[1])


def test_what_hemo_makes_public() -> None:
    # four functions, and the two constants that say in what units they work
    own = {
        name
        for name, value in vars(hemo).items()
        if callable(value) and value.__module__ == hemo.__name__ and not name.startswith("_")
    }
    assert own == {"relative_viscosity", "conductance", "path_sum", "solve"}
    constants = {name for name in vars(hemo) if name.isupper() and not name.startswith("_")}
    assert constants == {"MMHG", "PLASMA"}
