exec(open("/dev/shm/look2/feet_tests1.py").read().split('edit("octa_helpers.py",[')[0])
edit("octa_helpers.py",[
('''Tables = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]
''','''Tables = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]
# The names of the roles of the vessels that run from bed to bed, as the format has them.
RISING_VENULE, ARTERIOLE_BETWEEN = "venule between beds", "arteriole between beds"
'''),
('''A preset with the seven forms that are off by default all on is made here too, with a scan
''','''A preset with the eight forms that are off by default all on is made here too, with a scan
'''),
('''takes; a little eye with two capillary beds; the synthetic network on which the core of
''','''takes; a little eye with two capillary beds; vessels that run from bed to bed for either
(``with_risers``); the synthetic network on which the core of
'''),
])
edit("test_octa_forms.py",[
('''from octa_helpers import (
    ARTERY,
''','''from octa_helpers import (
    ARTERIOLE_BETWEEN,
    ARTERY,
'''),
('''    PATTERN,
    Tables,
''','''    PATTERN,
    RISING_VENULE,
    Tables,
'''),
('''    with_every_form,
    with_tissue_between,
)
''','''    with_every_form,
    with_risers,
    with_tissue_between,
)
'''),
('''from vivarium_eye_vessels.octa.compose import (
    flow_factor,
''','''from vivarium_eye_vessels.octa.compose import (
    flow_factor,
    grey_at_feet,
'''),
('''def test_the_loss_and_the_grey_go_by_one_projection_of_the_vessels_above(
''','''# ----------------------------------------------------------------------------
# the soft grey about the feet of rising venules
# ----------------------------------------------------------------------------
# Vessels that run straight up: their place, the depths of their two ends and their role. In
# the flat retina the deep slab of the tests holds the depths from 140 to 200 um. The first
# three rise from it, the third of them from beside the field; the fourth ends above it, and
# the last brings blood to it.
RISERS = (
    ((0.105, 0.205), (160.0, 60.0), RISING_VENULE),
    ((-0.25, -0.1), (190.0, 90.0), RISING_VENULE),
    ((0.55, 0.0), (150.0, 60.0), RISING_VENULE),
    ((0.3, -0.3), (120.0, 60.0), RISING_VENULE),
    ((-0.3, 0.3), (160.0, 60.0), ARTERIOLE_BETWEEN),
)
FEET = [place for place, _, _ in RISERS[:3]]


def at_feet_by_hand(
    level: float, sigma_um: float, x: np.ndarray, y: np.ndarray, feet: Sequence = FEET
) -> np.ndarray:
    """A level times the sum of the Gaussians of the distances of places (mm) from feet."""
    grey = np.zeros(np.broadcast(x, y).shape)
    with np.errstate(under="ignore"):
        for foot_x, foot_y in feet:
            away_um = 1000.0 * np.hypot(x - foot_x, y - foot_y)
            grey += level * np.exp(-0.5 * (away_um / sigma_um) ** 2)
    return grey


def with_feet(device: Preset, level: float, sigma_um: float) -> Preset:
    """A preset whose deep slab has its projections removed and a soft grey where venules
    rise from it."""
    removing = with_slab(device, "deep", removal=True)
    return dataclasses.replace(removing, foot_grey=(level, sigma_um))


def places_of_the_a_scans() -> tuple[np.ndarray, np.ndarray]:
    """x and y (mm) of the A-scans of the small pattern."""
    along = -0.495 + 0.01 * np.arange(100)
    return np.meshgrid(along, -along)


def test_a_slab_has_its_feet_where_the_venules_between_beds_end_in_it() -> None:
    """A foot is the deep end of a venule between beds, whichever end its pieces name first:
    not a node on its way, not the end of an arteriole and not that of a capillary. A slab
    has those that lie between its bounds, beside the field as well, and the slab of all has
    those of either. Where two venules join on their way up each has its foot, and none is
    where they join."""
    eye = network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)])
    device = with_feet(small(), 0.2, 50.0)

    def places(tables: Tables, slab: str) -> list[tuple[float, float]]:
        found = build_scene(*tables, FLAT, device).slabs[slab].feet
        x, y = (found[:, 0] - 32) / 400 - 0.5, 0.5 - (found[:, 1] - 32) / 400
        return sorted(zip(x.round(9).tolist(), y.round(9).tolist()))

    tables = with_risers(eye, RISERS)
    assert places(tables, "deep") == sorted(FEET)
    assert places(tables, "superficial") == [RISERS[3][0]]
    assert places(tables, "all") == sorted([*FEET, RISERS[3][0]])
    assert places(eye, "deep") == []

    nodes, segments, meta = with_risers(
        eye, [((x, 0.1), (160.0, 80.0), RISING_VENULE) for x in (0.0, 0.2)]
    )
    upper = nodes.index[nodes["depth"].round(9) == 0.08]
    assert len(upper) == 2
    trunk = with_risers((nodes, segments, meta), [((0.1, 0.1), (60.0, 40.0), RISING_VENULE)])
    joined = trunk[1].copy()
    first = int(trunk[0].index[-3])
    piece = joined.iloc[[-1]]
    ways = [piece.assign(a=int(node), b=first) for node in upper]
    joined = pd.concat([joined, *ways], ignore_index=True)
    assert places((trunk[0], joined, meta), "deep") == [(0.0, 0.1), (0.2, 0.1)]
    assert places((trunk[0], joined, meta), "superficial") == []


def test_the_grey_about_a_foot_is_a_gaussian_where_the_a_scans_read() -> None:
    """The grey is the level times the sum of a Gaussian about every foot of the slab, those
    beside the field among them; an A-scan with the shift (sx, sy) has it of the place that
    lies sx fine pixels to its right and sy above. A preset without the form has none."""
    tables = with_risers(network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)]), RISERS)
    made = build_scene(*tables, FLAT, with_feet(small(), 0.2, 50.0))
    x, y = places_of_the_a_scans()
    still = grey_at_feet(made, "deep")
    np.testing.assert_allclose(still, at_feet_by_hand(0.2, 50.0, x, y), atol=1e-12)
    assert still[29, 60] == pytest.approx(0.2, rel=1e-3) and still[50, 99] > 0.1
    shifts = np.random.default_rng(3).integers(-9, 10, (100, 100, 2))
    moved = at_feet_by_hand(0.2, 50.0, x + 0.0025 * shifts[..., 0], y + 0.0025 * shifts[..., 1])
    np.testing.assert_allclose(grey_at_feet(made, "deep", shifts), moved, atol=1e-12)
    assert not grey_at_feet(build_scene(*tables, FLAT, small()), "deep").any()
    with pytest.raises(ValueError, match="no slab"):
        grey_at_feet(made, "choroid")


def test_a_picture_has_the_grey_about_a_foot_once_its_backgrounds_are_taken() -> None:
    """The deep picture of a scan with static noise is what is left of it when the display
    has taken its local background, with the grey laid on, and what is below 0 after that is
    black. So between the vessels about a foot the noise shows that is black elsewhere. A
    shadow and a tilt dim the grey as they dim a flow. Nothing else of the scan changes: not
    the other slabs, not the linear picture and not the picture before the removal."""
    level, sigma_um, share, wide = 0.3, 50.0, 0.8, 4.0
    display = dataclasses.replace(
        small().display, local_background=(share, 10.0 * wide), row_offset_removal=0.0
    )
    plain = with_slab(small(smooth_px=0.0, display=display), "deep", removal=True)
    device = with_feet(plain, level, sigma_um)
    tables = with_risers(little_eye(), RISERS)
    scan = Acquisition(motion=0.0, signal=-0.6, tilt=0.2, floaters=1)
    before, shot = (acquire(build_scene(*tables, FLAT, one), 4, scan) for one in (plain, device))
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}

    of_flow = flow_factor(
        shot.record["reflectance_log10"].astype(np.float64), -0.6, device.flow_coupling
    )
    assert of_flow.min() < 0.8 * of_flow.max()
    picture = shot.linear["deep"].astype(np.float64)
    weights = weights_of(wide, 100, around=False)
    grey = at_feet_by_hand(level, sigma_um, *places_of_the_a_scans()) * of_flow
    ready = picture - share * (weights @ picture @ weights.T) + grey
    black, white = display.black, float(shot.record["white"])
    shown = np.clip((np.maximum(ready, 0.0) - black) / (white - black), 0.0, 1.0)
    by_hand = 255.0 * shown**display.gamma
    np.testing.assert_allclose(shot.images["deep"], by_hand, atol=1.0)
    foot = np.s_[25:34, 56:65]
    assert before.images["deep"][foot].min() == 0 < shot.images["deep"][foot].min()


def test_a_displaced_scan_has_the_grey_where_its_a_scans_read_and_none_in_a_blink() -> None:
    """Two volumes with events, a drift and a blink: the grey of each lies where the shifts
    in the record of the shot say, nothing of it is in the B-scans that a blink took, and
    the picture has the mean of the two."""
    device = with_feet(small("angiovue_6mm_hd", smooth_px=0.0), 0.3, 40.0)
    display = dataclasses.replace(
        device.display, local_background=(0.0, 0.0), row_offset_removal=0.0, gamma=1.0
    )
    device = with_drift(dataclasses.replace(device, display=display), 3.0)
    empty = network([vessel((0.0, 2.0), 0.0, 8.0, 160.0, bed=3)])
    made = build_scene(*with_risers(empty, RISERS), FLAT, device)
    x, y = places_of_the_a_scans()
    scan = Acquisition(speckle=0.0, background=0.0, tails=0.0, motion=2.0, blinks=1)
    shot = acquire(made, 5, scan)
    shifts, blink = shot.record["shift_px"], shot.record["blink"]
    assert len(shifts) == 2 and np.ptp(shifts) > 4 and blink.any()
    volumes = [
        at_feet_by_hand(0.3, 40.0, x + 0.0025 * one[..., 0], y + 0.0025 * one[..., 1])
        for one in shifts
    ]
    taken = [
        np.isin(np.arange(100), [line for line, lost in enumerate(volume["blink"]) if lost])
        for volume in shot.record["volumes"]
    ]
    kept = [~taken[0][:, None], ~taken[1][None, :]]
    grey = (volumes[0] * kept[0] + volumes[1] * kept[1]) / 2.0
    flow = shot.linear["deep"].astype(np.float64)
    away = flow == 0.0
    white = float(shot.record["white"])
    expected = 255.0 * np.clip(grey / white, 0.0, 1.0)
    np.testing.assert_allclose(shot.images["deep"][away], expected[away], atol=1.0)
    assert away.mean() > 0.9 and expected.max() > 100


def test_the_black_hides_no_vessel_that_stands_on_the_grey_about_a_foot() -> None:
    """A deep vessel whose flow is a third of a wide one's runs over a foot, in a scan whose
    black lies above it: what the scan can show has it where the grey of the foot covers as
    much of the black as leaves one grey level, and nowhere else."""
    plain = on_a_plain_display()
    by_speed = plain.flow_alpha_per_ms * plain.interscan_ms / plain.flow_v_ref
    slow = -math.log(1.0 - 0.33) / by_speed
    tables = network([vessel((0.0, 0.205), 0.0, 30.0, 170.0, speed=slow, bed=3)])
    device = with_feet(plain, 0.4, 60.0)
    made = build_scene(*with_risers(tables, RISERS[:1]), FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0, motion=0.0, black_shift=0.5)
    shot = acquire(made, 1, scan)
    of_the_vessel = float(shot.linear["deep"][29, 5])
    assert 0.25 < of_the_vessel < 0.4
    along, y = -0.495 + 0.01 * np.arange(100), 0.205
    grey = at_feet_by_hand(0.4, 60.0, along, np.full(100, y), RISERS[0][:1])
    black = device.display.black + 0.5
    one_level = (float(shot.record["white"]) - black) / 255.0
    margin = of_the_vessel - (black + one_level - np.minimum(grey, black))
    sure = np.abs(margin) > 0.01
    visible = labels(made, shot, ["deep"], policies=False)["visible_deep"][29].astype(bool)
    assert (margin > 0).any() and (margin < 0).any()
    assert np.array_equal(visible[sure], (margin > 0)[sure])


def test_the_loss_and_the_grey_go_by_one_projection_of_the_vessels_above(
'''),
('''import numpy as np
import pytest
from octa_helpers import (
''','''import numpy as np
import pandas as pd
import pytest
from octa_helpers import (
'''),
])
