"""What nine forms of a preset make of a picture of the OCTA instrument, each of them off
unless a preset has it. Five say what the removal of projections does to a slab: it takes flow
by a power of what the scan shows above the slab (``removal_power``); it goes by the mean of
that about the place, for the flow as for the noise (``removal_reach_um``); it does the less
to the noise the less flow of its own the slab shows about the place (``removal_noise_near``);
a share of the flow that it takes comes back as a soft grey (``removal_even``); and such a
slab loses a wide background of its own (``removal_wide``). Two belong to the display: the
offset of a row is taken from it as a factor on the row (``row_offset_rule``), and the curve
is straight near the black and bends near the white (``shoulder``). The blur beyond the
beam is another across the rows of a picture than along them (``smooth_across``). And the
speckle of neighbouring B-scans is alike, as the spots of a beam overlap (``speckle_across``).

Each rule is worked out a second time here, with code of the tests' own, from the maps of a
shot and from scans of the same seed under the preset without the form, and the speckle from
the numbers that the generator of a cell gives. A Gaussian is the
product with the matrices of its weights. Under a device that leaves nothing of a tail the
deep picture of a scan without noise is the flow of the slab, its superficial picture is what
the scan shows above that slab, and the deep picture of an eye without deep vessels is the
noise of the slab: from these three a test puts the picture with the form together. Then it
says what the form is for: what is left under a thin vessel and under a wide one, which grain
a slab has from the vessels above it, what a dark middle shows, which black stays black.

The networks are level vessels along the rows and the columns of a pattern of 100 A-scans a
side, and the little eye of the helpers. Nothing is downloaded, and no test reads a file from
outside the package.
"""

import dataclasses
import math
from collections.abc import Iterable, Iterator
from typing import Any

import numpy as np
import pytest
from octa_helpers import (
    FLAT,
    PATTERN,
    Tables,
    digests,
    event,
    little_eye,
    network,
    planted,
    scan_with,
    vessel,
)

from vivarium_eye_vessels.octa.acquire import (
    CELL_KEY,
    Shot,
    acquire,
    grey_levels,
    processed,
    speckle_normals,
)
from vivarium_eye_vessels.octa.presets import PRESETS, Display, Preset, SlabRule, preset
from vivarium_eye_vessels.octa.randomise import STREAMS, Acquisition
from vivarium_eye_vessels.octa.scene import build_scene

# Scans that lie still: with speckle and noise, with speckle alone, and without either.
STILL = Acquisition(motion=0.0)
FLOW = Acquisition(background=0.0, motion=0.0)
SMOOTH_FLOW = Acquisition(speckle=0.0, background=0.0, motion=0.0)
# The arrays of a shot that the picture of a deep slab without its projections changes.
OF_THE_DEEP = {"images.deep", "linear.deep"}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# devices, vessels and a Gaussian of the tests' own
# ----------------------------------------------------------------------------
def removing(name: str = "plex_3mm", **changes: Any) -> Preset:
    """A device of the small pattern, 100 A-scans 10 um apart, that removes the projections
    of its deep slab, leaves nothing of a tail there and sees through a wide vessel."""
    device = preset(name, **{**PATTERN, "removal_residue": 0.0, "looks_max": 40.0, **changes})
    return with_deep(device, removal=True)


def with_deep(device: Preset, **changes: Any) -> Preset:
    """A preset with another rule for its deep slab."""
    rule = dataclasses.replace(device.slabs["deep"], **changes)
    return dataclasses.replace(device, slabs={**device.slabs, "deep": rule})


def with_display(device: Preset, **changes: Any) -> Preset:
    """A preset with other numbers of its display."""
    return dataclasses.replace(device, display=dataclasses.replace(device.display, **changes))


def scan(eye: Tables, device: Preset, settings: Acquisition) -> Shot:
    """The scan of one seed of an eye."""
    return acquire(build_scene(*eye, FLAT, device), 5, settings)


def over_row(row: int, lumen_um: float) -> dict[str, Any]:
    """A vessel of the superficial slab along a row of A-scans."""
    return vessel((0.0, 0.495 - 0.01 * row), 0.0, lumen_um, 45.0)


def along_columns(columns: Iterable[int], lumen_um: float = 20.0) -> list[dict[str, Any]]:
    """Vessels of the deep slab, each along a column of A-scans."""
    return [
        vessel((-0.495 + 0.01 * column, 0.0), 90.0, lumen_um, 170.0, bed=3)
        for column in columns
    ]


def weights_of(sigma: float, count: int) -> np.ndarray:
    """A Gaussian over ``count`` numbers in a row as the matrix of its weights: line n has
    what the number n takes of each. It ends four sigmas from its middle, and beyond an end
    of the row it reads the last number."""
    reach = int(4.0 * sigma + 0.5)
    matrix = np.zeros((count, count))
    for step in range(-reach, reach + 1):
        weight = math.exp(-0.5 * (step / sigma) ** 2) if step else 1.0
        read = np.clip(np.arange(count) + step, 0, count - 1)
        np.add.at(matrix, (np.arange(count), read), weight)
    return matrix / matrix.sum(axis=1, keepdims=True)


def mean_about(a_map: np.ndarray, across: float, along: float | None = None) -> np.ndarray:
    """The mean of a map about every place under a Gaussian of a sigma across the rows and one
    along them, in A-scans; one sigma is for both."""
    rows, columns = a_map.shape
    along = across if along is None else along
    return weights_of(across, rows) @ a_map @ weights_of(along, columns).T


def in_64_bits(a_map: np.ndarray) -> np.ndarray:
    """A map of a shot in 64 bits."""
    return a_map.astype(np.float64)


def apart(one: Shot, other: Shot) -> set[str]:
    """The arrays and the maps of the record that are not the same to the bit in two shots, or
    that one of them alone has."""
    first, second = digests(one, record=True), digests(other, record=True)
    return {name for name in {*first, *second} if first.get(name) != second.get(name)}


# ----------------------------------------------------------------------------
# what the removal takes from the flow, and from the noise
# ----------------------------------------------------------------------------
def test_by_a_power_a_thin_vessel_takes_little_and_a_wide_one_all() -> None:
    """A vessel of 60 um and one of 9 um lie along rows above a slab whose own vessels run
    along columns, in a scan without speckle: what it shows above the slab is the noise-free
    signal of the superficial one, 1 over the wide vessel and 0.62 over the thin one. The deep
    picture is, at every A-scan, 1 less 0.9 times that signal to the power of the preset, of
    the picture without a loss, and the record has the share. So the wide vessel takes nine
    tenths of the flow whatever the power is. The thin one takes 0.24 as much with a power of
    3, 0.62 as much with a power of 1 and 0.79 as much with one of a half."""
    eye = network([over_row(29, 60.0), over_row(69, 9.0), *along_columns(range(2, 100, 6))])
    plain = scan(eye, removing(), SMOOTH_FLOW)
    above, own = in_64_bits(plain.clean["superficial"]), in_64_bits(plain.linear["deep"])
    for power, by_power, of_thin in (
        (0.5, np.sqrt(above), 0.79),
        (1.0, above, 0.62),
        (3.0, above * above * above, 0.24),
    ):
        device = removing(removal_loss=0.9, removal_power=power)
        shot = scan(eye, device, SMOOTH_FLOW)
        lost = 0.9 * by_power
        np.testing.assert_allclose(shot.linear["deep"], (1.0 - lost) * own, atol=1e-6)
        np.testing.assert_allclose(shot.record["lost_to_removal"]["deep"], lost, atol=1e-6)
        taken = 1.0 - shot.linear["deep"] / own
        np.testing.assert_allclose(taken[29], 0.9, atol=2e-3)
        np.testing.assert_allclose(taken[69], 0.9 * of_thin, atol=5e-3)
        assert apart(shot, plain) == {*OF_THE_DEEP, "lost_to_removal.deep"}


@pytest.mark.parametrize("part", ["flow", "noise"])
def test_an_evened_removal_writes_no_grain_of_the_vessels_above_into_a_slab(
    part: str,
) -> None:
    """Three vessels of 60 um lie along rows above a slab, in a scan with speckle. Either the
    slab is a sheet of flow, of which the removal takes 0.8 times the power 1.6 of what lies
    above, or it holds noise alone, from which the removal takes a level of 0.05 V times what
    lies above. That is worked out from the picture above: from the picture itself, held at
    one V, and with a reach of 30 um from its mean about the place, held at one V then.

    Over the plateau of the vessels their picture is a grain about one level. What share of
    the flow, or of the level, the removal takes there is read from the deep pictures with it
    and without it. Without a reach it goes with that grain: where a vessel is brighter by a
    tenth of V than about the place the share is greater by about a tenth. With the reach it
    is greater there by less than a hundredth."""
    vessels = [over_row(row, 60.0) for row in (19, 49, 79)]
    if part == "flow":
        vessels += along_columns(range(0, 100, 5), 60.0)
        rule, settings = {"removal_loss": 0.8, "removal_power": 1.6}, FLOW
    else:
        rule, settings = {"removal_noise": (0.05, 0.0)}, STILL
    eye = network(vessels)
    shown = scan(eye, removing(), FLOW)
    above, plateau = (
        in_64_bits(shown.linear["superficial"]),
        shown.clean["superficial"] > 0.99,
    )
    plain = shown if settings == FLOW else scan(eye, removing(), settings)
    before = in_64_bits(plain.linear["deep"])
    grain = above - mean_about(above, 3.0)
    assert plateau.sum() > 800 and grain[plateau].std() > 0.05 and above.max() > 1.1

    goes_with_the_grain = {}
    for reach_um in (0.0, 30.0):
        device = removing(**rule, removal_reach_um=reach_um)
        after = in_64_bits(scan(eye, device, settings).linear["deep"])
        held = np.minimum(mean_about(above, reach_um / 10.0), 1.0)
        if part == "flow":
            by_hand, taken = (1.0 - 0.8 * held**1.6) * before, 1.0 - after / before
        else:
            by_hand, taken = np.maximum(before - 0.05 * held, 0.0), (before - after) / 0.05
        np.testing.assert_allclose(after, by_hand, atol=1e-6)
        seen = plateau & (after > 0)
        slope, _ = np.polyfit(grain[seen], taken[seen], 1)
        goes_with_the_grain[reach_um] = slope
    assert 0.8 < goes_with_the_grain[0.0] < 1.2
    assert abs(goes_with_the_grain[30.0]) < 0.1


@pytest.mark.parametrize("settings", [SMOOTH_FLOW, FLOW], ids=["smooth", "speckled"])
def test_a_part_of_the_flow_that_is_lost_comes_back_as_a_soft_grey(
    settings: Acquisition,
) -> None:
    """A vessel of 60 um lies along a row above a slab whose own vessels, along columns, fill
    the left half of the field, and the removal takes all the flow under one V. With a share
    of 0.4 and a reach of 30 um the deep picture is the one without them, and more at every
    A-scan by 0.4 times the share that is lost there times the mean about the place of the
    flow that the slab had before the loss, with its gain. The record has what came back.

    So under the vessel the slab, which is nearly black without the form, is a grey of about
    four tenths of what it shows beside it, without the pattern of its own vessels. In the
    empty half of the field nothing comes back. The picture before the removal and every map
    but those of the deep picture are what they are without the form."""
    eye = network([over_row(29, 60.0), *along_columns(range(2, 50, 6))])
    plain = with_deep(removing(), gain=1.3)
    losing = dataclasses.replace(plain, removal_loss=1.0)
    evened = dataclasses.replace(losing, removal_even=(0.4, 30.0))
    own = in_64_bits(scan(eye, plain, settings).linear["deep"])
    without, shot = (scan(eye, device, settings) for device in (losing, evened))
    back = 0.4 * without.record["lost_to_removal"]["deep"] * mean_about(own, 3.0)
    np.testing.assert_allclose(shot.linear["deep"], without.linear["deep"] + back, atol=1e-6)
    np.testing.assert_allclose(shot.record["back_from_removal"]["deep"], back, atol=1e-6)
    assert without.record["back_from_removal"] == {}
    assert apart(shot, without) == {*OF_THE_DEEP, "back_from_removal.deep"}

    under, beside, among = slice(28, 31), slice(45, 100), slice(12, 36)
    dark, grey = (one.linear["deep"][under, among] for one in (without, shot))
    light = shot.linear["deep"][beside, among]
    assert dark.mean() < 0.2 * light.mean()
    assert 0.35 * light.mean() < grey.mean() < 0.55 * light.mean()
    # along the row the vessels of the slab are gone from what came back
    assert np.ptp(back[29, among]) < 0.1 * np.ptp(own[29, among])
    assert (
        not shot.linear["deep"][:, 70:].any() and without.linear["superficial"][29, 70:].all()
    )


def test_the_noise_of_a_dark_middle_is_under_a_vessel_what_it_is_beside_it() -> None:
    """A vessel of 60 um lies along a row above a slab whose own vessels, along columns, fill
    the left half of the field, in a scan with speckle and noise. The removal multiplies the
    noise under that vessel by 1.2 and takes 0.06 V from it, all of this times what the scan
    shows above, held at one V. With ``removal_noise_near`` that is less in the ratio of the
    mean of the slab's own flow about the place, under 30 um, to 0.2 V, where it is below it.
    The deep picture is the larger of the flow of the slab and of the noise that is left.

    So the empty half of the slab has the noise that it has under a device that takes nothing
    from its noise, to the bit, and as much of it under the vessel above as beside it, where
    the removal without the form leaves less than two thirds. Among its own vessels the slab
    is what it is without the form, to the bit."""
    over, taken = over_row(29, 60.0), (0.06, 0.2)
    eye = network([over, *along_columns(range(2, 50, 6))])
    noise = in_64_bits(scan(network([over]), removing(), STILL).linear["deep"])
    plain, flow = (scan(eye, removing(), settings) for settings in (STILL, FLOW))
    above, own = (in_64_bits(flow.linear[slab]) for slab in ("superficial", "deep"))
    everywhere, near = (
        scan(eye, removing(removal_noise=taken, **more), STILL)
        for more in ({}, {"removal_noise_near": (0.2, 30.0)})
    )
    about = mean_about(own, 3.0)
    for shot, share in ((everywhere, 1.0), (near, np.where(about < 0.2, about / 0.2, 1.0))):
        done = share * np.where(above < 1.0, above, 1.0)
        left = noise + (0.2 * noise - 0.06) * done
        by_hand = np.maximum(own, np.where(left > 0.0, left, 0.0))
        np.testing.assert_allclose(shot.linear["deep"], by_hand, atol=1e-6)
        assert apart(shot, plain) == OF_THE_DEEP

    deep, less = near.linear["deep"], everywhere.linear["deep"]
    empty, under = slice(70, 100), slice(27, 32)
    assert np.array_equal(deep[:, empty], plain.linear["deep"][:, empty])
    beside = deep[40:, empty].mean()
    assert deep[under, empty].mean() == pytest.approx(beside, rel=0.15)
    assert less[under, empty].mean() < 0.65 * beside
    whole = about > 0.201
    assert whole[under].any() and np.array_equal(deep[whole], less[whole])


def with_the_rules_of_a_removal(device: Preset, level_v: float = 0.1) -> Preset:
    """A device whose removal takes flow and noise by an evened copy of what lies above, gives
    a part of the flow back and leaves a faint copy of the vessels above. Where the slab
    shows less flow of its own about the place than ``level_v``, the noise loses less."""
    return dataclasses.replace(
        device,
        removal_loss=0.7,
        removal_power=1.6,
        removal_reach_um=12.0,
        removal_noise=(0.04, 0.8),
        removal_noise_near=(level_v, 45.0),
        removal_even=(0.3, 55.0),
        removal_grey=0.15,
    )


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_rules_of_a_removal_act_together_and_the_faint_copy_is_not_evened(
    name: str,
) -> None:
    """The deep picture of the little eye under a device of one volume and of one of two, with
    all these rules of a removal at once, is put together from three scans without them: of
    the flow of the slab, of what lies above it, and of its noise. What lies above is evened
    and held at one V. The flow loses a share that goes with the power 1.6 of it. The noise
    loses a level and is rougher in proportion to it, and less so at the half of the places
    about which the slab shows less flow of its own than the median. The larger of the two is
    shown, and on it lie what comes back of the flow and the faint copy of the vessels above,
    which goes by the picture above as it is. The picture before the removal and the other
    slabs are what they are without these rules."""
    eye, plain = little_eye(), with_deep(removing(name), gain=1.2)
    before, flow = (scan(eye, plain, settings) for settings in (STILL, FLOW))
    noise = in_64_bits(scan(network([over_row(29, 60.0)]), plain, STILL).linear["deep"])
    above, own = (in_64_bits(flow.linear[slab]) for slab in ("superficial", "deep"))
    # the gain of the slab is on the flow that it shows and not on that by which this goes
    about = mean_about(own, 4.5) / 1.2
    median = float(np.median(about))
    share = np.where(about < median, about / median, 1.0)
    assert share.min() < 0.8
    shot = scan(eye, with_the_rules_of_a_removal(plain, median), STILL)
    held = np.minimum(mean_about(above, 1.2), 1.0)
    lost = 0.7 * held**1.6
    left = np.maximum(noise + held * share * (0.8 * noise - 0.04), 0.0)
    back, copy = 0.3 * lost * mean_about(own, 5.5), 0.15 * above
    by_hand = np.maximum((1.0 - lost) * own, left) + back + copy
    np.testing.assert_allclose(shot.linear["deep"], by_hand, atol=2e-6)
    maps = {"lost_to_removal": lost, "back_from_removal": back, "grey_of_removal": copy}
    for of_the_record, expected in maps.items():
        found = shot.record[of_the_record]["deep"]
        np.testing.assert_allclose(found, expected, atol=1e-6, err_msg=of_the_record)
    assert apart(shot, before) == {*OF_THE_DEEP, *(f"{one}.deep" for one in maps)}


def test_the_rules_of_a_removal_do_nothing_where_nothing_is_removed() -> None:
    """A scan whose tails are off has nothing to remove, and a device may remove nothing from
    its deep slab: in both every picture, every map and the record of what was lost, left and
    given back are to the bit what they are under a device without these rules."""
    eye, plain = little_eye(), removing()
    for device, settings in (
        (plain, dataclasses.replace(STILL, tails=0.0)),
        (with_deep(plain, removal=False), STILL),
    ):
        without, shot = (
            scan(eye, one, settings) for one in (device, with_the_rules_of_a_removal(device))
        )
        assert not apart(shot, without)
        assert shot.record["lost_to_removal"] == shot.record["back_from_removal"] == {}


# ----------------------------------------------------------------------------
# the display
# ----------------------------------------------------------------------------
@pytest.mark.parametrize(
    "of_all, narrow",
    [((0.2, 120.0), (0.0, 0.0)), ((0.0, 0.0), (0.6, 20.0))],
    ids=["beside-a-wide-one", "beside-a-narrow-one"],
)
def test_a_slab_without_its_projections_loses_a_wide_background_of_its_own(
    of_all: tuple[float, float], narrow: tuple[float, float]
) -> None:
    """Under a preset with a ``removal_wide`` the deep picture loses that share of its mean
    over that reach, and the slabs from the inner surface lose the ``background_wide`` of the
    display, or nothing where it has none: every picture is worked out in grey levels from
    what the shot has of it before its display. The local background is that of the display,
    and for the deep slab the ``removal_background`` where the preset has one. Nothing but the
    exported deep picture is another than without the form, and it stays as it is where the
    device removes nothing."""
    plain = with_display(
        removing(removal_background=narrow),
        black=0.02,
        white=0.8,
        row_offset_removal=0.0,
        local_background=(0.3, 40.0),
        background_wide=of_all,
    )
    device = dataclasses.replace(plain, removal_wide=(0.45, 70.0))
    eye = little_eye()
    before, shot = (scan(eye, one, STILL) for one in (plain, device))
    of_the_deep = (narrow if narrow[0] else (0.3, 40.0), (0.45, 70.0))
    for slab in ("deep", "superficial", "all"):
        backgrounds = of_the_deep if slab == "deep" else ((0.3, 40.0), of_all)
        picture = in_64_bits(shot.linear[slab])
        left = picture.copy()
        for share, sigma_um in backgrounds:
            left -= share * mean_about(picture, sigma_um / 10.0)
        by_hand = 255.0 * np.clip((left - 0.02) / 0.78, 0.0, 1.0)
        assert np.abs(shot.images[slab] - by_hand).max() < 0.501, slab
    assert apart(shot, before) == {"images.deep"}
    assert np.abs(in_64_bits(shot.images["deep"]) - before.images["deep"]).max() > 10
    kept, as_before = (
        scan(eye, with_deep(one, removal=False), STILL) for one in (device, plain)
    )
    assert not apart(kept, as_before)


def by_rows(rule: str, over_um: float = 0.0) -> Display:
    """A display that takes the offsets of the rows of a picture by a rule, and no more."""
    return dataclasses.replace(
        PRESETS["plex_3mm"].display,
        local_background=(0.0, 0.0),
        row_offset_removal=1.0,
        row_offset_over_um=over_um,
        row_offset_rule=rule,
    )


@pytest.mark.parametrize("over_um", [0.0, 70.0])
def test_the_offset_of_a_row_is_a_factor_on_it_between_a_fifth_and_five(
    over_um: float,
) -> None:
    """Under the rule "factor" a picture is multiplied at every place by 1 less a share: the
    offset of its row there as a part of the mean of the row. The mean is that of the whole
    row or that about the place, the offset is what it lies above the trend of these means
    over 15 rows, and the factor is a fifth at the least and five at the most. This is worked
    out place by place, for all of the offset and for half of it, on a picture in which three
    in ten places are black, one row is twelve times as bright as the others, one has a
    fiftieth of their light and one has none. What is black stays black."""
    numbers = np.random.default_rng(4)
    picture = 0.3 + 0.5 * numbers.random((60, 90))
    picture[numbers.random((60, 90)) < 0.3] = 0.0
    for row, times in ((3, 12.0), (22, 0.5), (45, 0.02), (57, 0.0)):
        picture[row] *= times

    def mean_of(row: np.ndarray) -> np.ndarray:
        """The mean of a row, or that about every place of it: its ends are mirrored."""
        if over_um == 0:
            return np.full(len(row), row.sum() / len(row))
        weights = np.exp(-0.5 * (np.arange(-28, 29) / 7.0) ** 2)
        longer = np.pad(row, 28, mode="symmetric")
        return np.convolve(longer, weights / weights.sum(), mode="valid")

    means = np.array([mean_of(row) for row in picture])
    trend = weights_of(15.0, 60) @ means
    for processing in (1.0, 0.5):
        by_hand, factors = np.zeros(picture.shape), []
        for row, place in zip(*np.nonzero(picture)):
            mean, about = means[row, place], trend[row, place]
            factors.append(min(max(1.0 - processing * (mean - about) / mean, 0.2), 5.0))
            by_hand[row, place] = factors[-1] * picture[row, place]
        assert max(factors) == 5.0 and (min(factors) == 0.2) == (processing == 1.0)
        found = processed(picture, by_rows("factor", over_um), processing, 10.0)
        np.testing.assert_allclose(found, by_hand, atol=1e-12)
        assert not found[picture == 0].any()


def test_a_row_that_is_brighter_by_a_factor_is_brought_back_and_its_black_stays_black() -> (
    None
):
    """Every row of a picture has the same levels, three in ten of them black, in an order of
    its own. Then one row is made brighter by a factor of 1.8 and one is given half of its
    light. Under the rule "factor" both are what they were, but for the twentieth that they
    move the trend by, and their black is black. Under the rule "amount" the black of the dim
    row is a grey, and the brightest place of the bright row is brighter than before by more
    than a third."""
    numbers = np.random.default_rng(9)
    levels = np.concatenate([np.zeros(27), np.linspace(0.3, 0.8, 63)])
    before = numbers.permuted(np.tile(levels, (60, 1)), axis=1)
    picture = before.copy()
    picture[30] *= 1.8
    picture[22] *= 0.5
    back, by_amount = (
        processed(picture, by_rows(rule), 1.0, 10.0) for rule in ("factor", "amount")
    )
    np.testing.assert_allclose(back, before, rtol=0.05)
    assert by_amount[22][before[22] == 0].min() > 0.15
    assert by_amount[30].max() > 1.33 * before[30].max()


def test_a_dim_run_of_b_scans_is_brought_back_in_a_scan_and_a_blink_stays_black() -> None:
    """In a scan of the little eye without noise, whose picture has no blur beyond the beam,
    four B-scans have a dark line of half the light, and a blink takes four others. Under the
    rule "factor" the exported pictures are what their maps before the display say, each row
    times the trend of the means of the rows over its own mean. So the dim B-scans are as
    bright as in the scan without a line, to an eighth; every place without flow is black, and
    so is the blink. Under the rule "amount" the ground of the dim B-scans and the blink are
    grey."""
    device = dataclasses.replace(removing(smooth_px=0.0), display=by_rows("factor"))
    device = with_display(device, black=0.0, white=1.4)
    dim, blink = slice(40, 44), slice(70, 74)
    line = event(40, kind="dark", gain=0.5, width=4)
    broken = planted(events=[line], blinks=[{"line": 70, "lines": 4}])
    made = build_scene(*little_eye(), FLAT, device)
    calm, shot = (scan_with(made, 5, FLOW, [plan]) for plan in (planted(), broken))
    for slab in ("superficial", "deep"):
        picture = in_64_bits(shot.linear[slab])
        means = picture.mean(axis=1)
        trend = weights_of(15.0, 100) @ means
        times = np.divide(trend, means, out=np.ones(100), where=means > 0)
        shown = np.minimum(picture * times[:, None] / 1.4, 1.0)
        assert np.abs(shot.images[slab] - 255.0 * shown).max() < 0.501, slab
        before, after = (in_64_bits(one.images[slab])[dim].mean() for one in (calm, shot))
        assert after == pytest.approx(before, rel=0.125), slab
        np.testing.assert_allclose(picture[dim], 0.5 * calm.linear[slab][dim], atol=1e-6)
        assert not shot.images[slab][picture == 0].any() and not picture[blink].any()
    subtracting = with_display(device, row_offset_rule="amount")
    grey = scan_with(build_scene(*little_eye(), FLAT, subtracting), 5, FLOW, [broken])
    ground = shot.linear["superficial"][dim] == 0
    assert ground.sum() > 20 and grey.images["superficial"][dim][ground].min() > 10
    assert grey.images["superficial"][blink].min() > 10


@pytest.mark.parametrize("gamma", [1.0, 0.7])
@pytest.mark.parametrize("shoulder", [0.3, 1.5, 6.0])
def test_a_shoulder_leaves_the_curve_straight_near_the_black(
    shoulder: float, gamma: float
) -> None:
    """With a shoulder c a level that has come a share x of the way from the black to the
    white, bent by the gamma, is shown as x (1 + c) / (1 + c x). Solved for x: the grey y of
    the way to 255 stands for the share y / (1 + c (1 - y)), and at that level every one of
    the 256 greys is found. Near the black the curve is a straight line that is 1 + c times as
    steep as without a shoulder: the first twelve greys lie at even steps of 1 / (1 + c) of a
    grey. It is 0 at the black and below, 255 at the white and above, never falls, and leaves
    no grey out."""
    black, white = 0.07, 0.68

    def shown(way: np.ndarray) -> np.ndarray:
        """The greys of levels that lie so far on the way, once the gamma is undone."""
        levels = black + (white - black) * way ** (1.0 / gamma)
        return grey_levels(levels, black, white, gamma, 256, shoulder)

    greys = np.arange(256)
    way = (greys / 255.0) / (1.0 + shoulder * (1.0 - greys / 255.0))
    assert np.array_equal(shown(way), greys)
    assert np.array_equal(shown(greys[:12] / 255.0 / (1.0 + shoulder)), greys[:12])
    along = grey_levels(np.linspace(0.0, 0.8, 60001), black, white, gamma, 256, shoulder)
    assert (np.diff(along.astype(int)) >= 0).all() and np.array_equal(np.unique(along), greys)
    ends = grey_levels(np.array([0.0, black, white, 0.8]), black, white, gamma, 256, shoulder)
    assert ends.tolist() == [0, 0, 255, 255]


def test_every_picture_of_a_shot_is_shown_with_the_shoulder_of_the_display() -> None:
    """The exported pictures of a scan are what their maps before the display say: what a
    level, bent by the gamma, lacks of the white is divided by 1 + c times what it has. The
    picture before the removal is shown by the same curve: it is that of a device that removes
    nothing. The maps of the shot are what they are without a shoulder."""
    plain = with_display(
        removing(removal_loss=0.6),
        black=0.05,
        white=0.9,
        gamma=0.8,
        local_background=(0.0, 0.0),
        row_offset_removal=0.0,
    )
    device = with_display(plain, shoulder=1.4)
    eye = little_eye()
    without, shot = (scan(eye, one, STILL) for one in (plain, device))
    pictures = {f"images.{slab}" for slab in shot.images}
    assert apart(shot, without) == {*pictures, "raw.deep"}
    for slab, picture in shot.linear.items():
        way = np.clip((in_64_bits(picture) - 0.05) / 0.85, 0.0, 1.0) ** 0.8
        by_hand = 255.0 * (1.0 - (1.0 - way) / (1.0 + 1.4 * way))
        assert np.abs(shot.images[slab] - by_hand).max() < 0.501, slab
    nothing_removed = scan(eye, with_deep(device, removal=False), STILL)
    assert np.array_equal(shot.raw["deep"], nothing_removed.images["deep"])
    assert not np.array_equal(shot.raw["deep"], shot.images["deep"])


# ----------------------------------------------------------------------------
# the blur beyond the beam
# ----------------------------------------------------------------------------
def widths(picture: np.ndarray) -> tuple[float, float]:
    """The variance, in A-scans squared, of the profile of a line along a row of a picture and
    of one along a column of it, each where the other is far off."""

    def variance(profile: np.ndarray) -> float:
        share, places = profile / profile.sum(), np.arange(len(profile))
        return float((share * (places - (share * places).sum()) ** 2).sum())

    return variance(picture[:, :40].sum(axis=1)), variance(picture[60:].sum(axis=0))


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_line_along_the_rows_and_one_across_them_are_widened_by_two_blurs(
    name: str,
) -> None:
    """A superficial vessel of 9 um lies along a row and one along a column, over a deep one.
    With a blur of 2 pixels and a share across the rows every map of a scan with speckle is
    that of the scan without a blur under a Gaussian of 2 pixels along the rows and of the
    share of it across them: the flow of the superficial and of the deep slab, the noise-free
    maps, the copy of the vessels above in a slab that shows nothing else, and what lies above
    the deep slab, by which it loses flow. So the variance of the line along the row grows by
    the square of the blur across, and that of the line along the column by the square of the
    blur along the rows, whatever the share is. With a share of 1 the blur is alike in every
    direction, as it is without the form. A device of two volumes blurs the rows and columns
    of its merged picture as one of one volume does."""
    plain = removing(name, removal_loss=0.8, smooth_px=0.0)
    of_deep = plain.slabs["deep"]
    copy = SlabRule(of_deep.top, of_deep.bottom, removal=False, gain=0.0)
    plain = dataclasses.replace(plain, slabs={**plain.slabs, "copy": copy})
    lines = [over_row(29, 9.0), vessel((0.205, 0.0), 90.0, 9.0, 45.0)]
    eye = network([*lines, vessel((0.0, 0.0), 40.0, 20.0, 170.0, bed=3)])
    slabs = ("superficial", "deep", "copy")
    sharp = scan(eye, plain, FLOW)
    whole = scan(eye, dataclasses.replace(plain, removal_loss=0.0), FLOW).linear["deep"]
    narrow = widths(in_64_bits(sharp.linear["superficial"]))
    for across in (0.4, 1.0, 1.7):
        device = dataclasses.replace(plain, smooth_px=2.0, smooth_across=across)
        shot = scan(eye, device, FLOW)

        def blurred(a_map: np.ndarray) -> np.ndarray:
            return mean_about(in_64_bits(a_map), 2.0 * across, 2.0)

        above = blurred(sharp.linear["superficial"])
        lost = 0.8 * np.minimum(above, 1.0)
        by_hand = {
            "superficial": above,
            "deep": (1.0 - lost) * blurred(whole),
            "copy": blurred(sharp.linear["copy"]),
        }
        for slab in slabs:
            np.testing.assert_allclose(shot.linear[slab], by_hand[slab], atol=1e-6)
            clean = blurred(sharp.clean[slab])
            np.testing.assert_allclose(shot.clean[slab], clean, atol=1e-6)
        np.testing.assert_allclose(shot.record["lost_to_removal"]["deep"], lost, atol=1e-6)
        of_row, of_column = widths(in_64_bits(shot.linear["superficial"]))
        assert of_row - narrow[0] == pytest.approx((2.0 * across) ** 2, rel=0.03)
        assert of_column - narrow[1] == pytest.approx(4.0, rel=0.03)


# ----------------------------------------------------------------------------
# the speckle across the B-scans
# ----------------------------------------------------------------------------
def weights_of_spots(alike: float) -> np.ndarray:
    """The weights of independent numbers in a row whose means at places m apart are alike by
    ``alike`` ^ (m^2), from the middle on: they are the numbers whose sum of cosines is the
    root of that of the likeness. They end where they fall below a ten-thousandth of the
    greatest, and the sum of all their squares is 1."""
    angles = 2.0 * np.pi * (np.arange(512) + 0.5) / 512
    spectrum = np.ones(512)
    for apart in range(1, 25):
        spectrum += 2.0 * alike ** (apart * apart) * np.cos(apart * angles)
    weights = np.array([(np.sqrt(spectrum) * np.cos(k * angles)).mean() for k in range(40)])
    weights = weights[: 1 + np.flatnonzero(np.abs(weights) >= 1e-4 * weights[0]).max()]
    return weights / math.sqrt(2.0 * float((weights**2).sum()) - weights[0] ** 2)


@pytest.mark.parametrize("rule", ["chain", "beam"])
@pytest.mark.parametrize("across", [0.35, 0.8])
@pytest.mark.parametrize("volume", [0, 1])
def test_the_speckle_of_b_scans_is_alike_by_the_square_of_their_distance(
    volume: int, across: float, rule: str
) -> None:
    """The B-scans of the first volume are the rows of a picture and those of the second its
    columns. With a likeness c across them the normal numbers of a cell are alike by c, c^4
    and c^9 at 1, 2 and 3 B-scans apart. They keep the mean 0 and the variance 1, and along a
    B-scan they are as alike as without it, by either rule of a row. The first and the last
    B-scans, of which some of the neighbours lie outside the picture, are no other: they are
    as strong as the others and as alike.

    They are put together here from the numbers of the generator of the cell. By the rule
    "chain" each B-scan is a series, every number made from the one before it; and then every
    B-scan is the weighted mean of those about it, of which as many are drawn beyond both ends
    of the volume as the weights reach."""
    corr, shape = 0.4, (380, 420)
    fast, slow = (1, 0) if volume == 0 else (0, 1)
    of = (9, "speckle", volume, 4, shape, corr)
    found = speckle_normals(*of, rule=rule, across=across)
    assert found.shape == shape

    def alike(b_scans: np.ndarray, apart: int) -> float:
        """How alike the lines of an array are that lie so far apart."""
        return float((b_scans[apart:] * b_scans[:-apart]).mean())

    by_b_scan, by_place = np.moveaxis(found, slow, 0), np.moveaxis(found, fast, 0)
    assert found.mean() == pytest.approx(0.0, abs=0.03)
    assert (found**2).mean() == pytest.approx(1.0, abs=0.04)
    for apart, power in ((1, 1), (2, 4), (3, 9)):
        assert alike(by_b_scan, apart) == pytest.approx(across**power, abs=0.04), apart
        along = corr**apart if rule == "chain" else corr**power
        assert alike(by_place, apart) == pytest.approx(along, abs=0.04), apart

    if rule == "chain":
        weights = weights_of_spots(across)
        reach = len(weights) - 1
        wider = [380, 420]
        wider[slow] += 2 * reach
        key = np.random.SeedSequence([9, STREAMS["speckle"], volume, 4 + CELL_KEY])
        drawn = np.moveaxis(np.random.default_rng(key).standard_normal(wider), slow, 0)
        series = drawn.copy()
        for place in range(1, shape[fast]):
            fresh = math.sqrt(1.0 - corr * corr) * drawn[:, place]
            series[:, place] = corr * series[:, place - 1] + fresh
        by_hand = np.zeros(by_b_scan.shape)
        for away in range(-reach, reach + 1):
            by_hand += weights[abs(away)] * series[reach + away : reach + away + shape[slow]]
        assert reach >= 3
        np.testing.assert_allclose(by_b_scan, by_hand, atol=1e-9)

    # the law at the borders, over the cells of a volume
    cells = np.array(
        [
            np.moveaxis(
                speckle_normals(
                    9, "speckle", volume, k, (24, 24), corr, rule=rule, across=across
                ),
                slow,
                0,
            )
            for k in range(300)
        ]
    )
    for b_scan in (0, 1, 22, 23):
        assert (cells[:, b_scan] ** 2).mean() == pytest.approx(1.0, abs=0.08), b_scan
    for first, second in ((0, 1), (22, 23)):
        of_two = (cells[:, first] * cells[:, second]).mean()
        assert of_two == pytest.approx(across, abs=0.08), first


@pytest.mark.parametrize("volume", [0, 1])
def test_without_a_likeness_of_b_scans_the_speckle_is_what_it_was_to_the_last_bit(
    volume: int,
) -> None:
    """With 0 the numbers of a cell are those without the argument, by either rule of a row and
    with a speckle that is correlated in depth. Without that depth they are the numbers of the
    generator where neighbours of a row have nothing in common either. A likeness as small as
    a number can be changes none by more than a rounding, and the greatest that is taken gives
    numbers as strong, of which neighbouring B-scans are next to the same; the next one above
    it is refused by its name."""
    shape = (30, 40)
    slow = 0 if volume == 0 else 1
    for rule in ("chain", "beam"):
        for depth_um in (0.0, 18.0):
            of = (3, "tail", volume, -2, shape, 0.3, depth_um, rule)
            assert np.array_equal(speckle_normals(*of, 0.0), speckle_normals(*of))
            assert not np.allclose(speckle_normals(*of, 0.3), speckle_normals(*of))
    key = np.random.SeedSequence([3, STREAMS["tail"], volume, CELL_KEY - 2])
    drawn = np.random.default_rng(key).standard_normal(shape)
    of = (3, "tail", volume, -2, shape, 0.0)
    assert np.array_equal(speckle_normals(*of, across=0.0), drawn)
    np.testing.assert_allclose(speckle_normals(*of, across=math.ulp(0.0)), drawn, atol=1e-12)

    most = speckle_normals(*of, across=0.9999)
    assert most.shape == shape and np.abs(np.diff(most, axis=slow)).max() < 0.1
    assert most.std() == pytest.approx(1.0, abs=0.35)
    with pytest.raises(
        ValueError, match=r"no more than 0\.9999 .*speckle_across.* got 0\.99995"
    ):
        speckle_normals(*of, across=0.99995)


def test_a_speckle_across_the_b_scans_is_in_depth_as_it_is_in_a_cell() -> None:
    """With a speckle that is correlated in depth the numbers of a cell are the weighted mean
    of those of the cells about it, each with its likeness across the B-scans: the ratio by
    which two of them stand for one is that without the likeness. So the numbers are again of
    unit variance, and alike across the B-scans as those of one cell are."""
    shape, across, depth_um = (300, 300), 0.6, 18.0
    found = speckle_normals(4, "speckle", 0, 7, shape, 0.2, depth_um, across=across)
    sigma = depth_um / math.sqrt(8.0 * math.log(2.0)) / 5.0
    weights = {away: math.exp(-0.5 * (away / sigma) ** 2) for away in range(-6, 7)}
    size = math.sqrt(sum(weight * weight for weight in weights.values()))
    by_hand = np.zeros(shape)
    for away, weight in weights.items():
        of_cell = speckle_normals(4, "speckle", 0, 7 + away, shape, 0.2, across=across)
        by_hand += weight / size * of_cell
    np.testing.assert_allclose(found, by_hand, atol=2e-3)
    assert (found**2).mean() == pytest.approx(1.0, abs=0.05)
    assert (found[1:] * found[:-1]).mean() == pytest.approx(across, abs=0.05)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_a_scan_has_the_likeness_of_b_scans_in_its_speckle_and_nowhere_else(
    name: str,
) -> None:
    """A scan of the little eye without speckle, with noise, tails, a shadow and motion, is the
    same with the form and without it, to the last bit: every picture and every map of the
    record. In a scan with speckle the flow of the slabs is another, and the noise-free maps,
    the reflectance, what moved, the unit of the picture and the counts are what they were."""
    plain = removing(name, removal_loss=0.5)
    device = dataclasses.replace(plain, speckle_across=0.4)
    eye = little_eye()
    settings = Acquisition(speckle=0.0, motion=2.0, floaters=1)
    without, smooth = (scan(eye, one, settings) for one in (plain, device))
    assert apart(smooth, without) == set() and len(digests(smooth, record=True)) > 20

    settings = dataclasses.replace(settings, speckle=1.0)
    without, shot = (scan(eye, one, settings) for one in (plain, device))
    others = apart(shot, without)
    assert {
        f"{part}.{slab}" for part in ("images", "linear") for slab in shot.images
    } <= others
    maps = ("clean", "reflectance", "rise", "line_gain", "blink", "displacement", "doubling")
    assert not [entry for entry in others if entry.startswith(maps)]
    for entry in ("plateau_gain", "counts", "strips"):
        assert shot.record[entry] == without.record[entry], entry
    for with_it, of_plain in zip(shot.record["volumes"], without.record["volumes"]):
        assert np.array_equal(with_it["shift_px"], of_plain["shift_px"])


def test_the_grain_of_a_wide_vessel_goes_on_from_one_b_scan_to_the_next() -> None:
    """A sheet of flow in a scan with speckle and no blur. Under a device of one volume the
    B-scans are the rows of its picture: without the form the grain of a row is not that of
    the next. With the likeness that the preset gives neighbours along a row the grain is as
    alike from row to row as along one. Along a row it is what it is without the form, and
    so is its strength."""
    eye = network([over_row(row, 60.0) for row in range(0, 100, 4)])
    grains = []
    for across in (0.0, 0.6):
        device = removing(smooth_px=0.0, speckle_corr=0.6, speckle_across=across)
        shot = scan(eye, device, FLOW)
        middle = np.s_[10:90, 10:90]
        assert shot.clean["superficial"][middle].min() > 0.95
        grain = in_64_bits(shot.linear["superficial"])[middle]
        grains.append((grain - grain.mean()) / shot.clean["superficial"][middle].mean())

    def alike(grain: np.ndarray, axis: int) -> float:
        lines = np.moveaxis(grain, axis, 0)
        return float((lines[1:] * lines[:-1]).mean() / (grain**2).mean())

    without, with_it = grains
    assert abs(alike(without, 0)) < 0.05 and alike(without, 1) > 0.3
    assert alike(with_it, 0) == pytest.approx(alike(without, 1), abs=0.06)
    assert alike(with_it, 1) == pytest.approx(alike(without, 1), abs=0.06)
    assert with_it.std() == pytest.approx(without.std(), rel=0.08)
