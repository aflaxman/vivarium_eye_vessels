"""Motion in a scan of the OCTA instrument: what the movement of the eye leaves in a
picture, as a plan and its arrays.

A device follows the eye while it scans, and scans a line again that a movement has spoilt.
Something is left all the same: a few B-scans that were taken a little beside their place, a
line that is too bright or too dark, a band that a blink took; and, for a preset that has
them, a drift that lays every B-scan a little aside of the one before, and seams at which it
jumps. This module draws what is left in the scan of a seed, as plain arrays over the B-scans
of a volume and over the A-scans of a picture. It makes no picture and reads no scene.

    one = plan(device, seed, volume=0, motion=1.0, blinks=0)   # the first volume
    rows, columns = strips(device, seed, motion=1.0)           # of the merged picture
    most = reach_px(device, beam_fwhm_um)                      # 24 fine pixels in focus
    moved, cut = shifts(grid, 0, one.offset_um, (rows, columns), most)
    raised = rise([one], [texture(shape, seed, 0)])            # the bright lines

**The plan of a volume** (:func:`plan`, :class:`Plan`). The numbers are those of the
record ``Motion`` of a preset, and ``motion`` is the setting of the scan: 1 in the
nominal scan, 0 for a scan without motion.

- *Events.* A volume has a Poisson number of events with the mean ``event_rate`` x
  ``motion``. An event begins on a B-scan that is at least two B-scans from either end
  of the volume. The eye is displaced there by a step, along x and along y each a
  uniform number between plus and minus ``offset_um`` x ``motion``, and stays so for a
  whole number of B-scans from ``hold_lines``; steps that are held on the same B-scan
  add. In the share ``bright_share`` of the events the first B-scan is a bright line,
  with a strength from ``bright_strength``: the movement fell between its repeats. In
  the share ``dark_share`` it is a dark line, with a gain from ``dark_gain``: it lost
  signal. The others have no line. A line covers one B-scan, and two in one event of
  six. Where two bright lines meet the stronger one stands, and the gains of dark
  lines multiply.
- *Raises.* Every B-scan is raised a little with the probability ``raise_share`` x
  ``motion``, which is 1 at the most, by an exponential number of the mean
  ``raise_mean``: a bright line that is too faint to be seen as one.
- *The drift.* The eye never lies still. With ``drift_um`` above 0 it makes a step from
  every B-scan to the next, along x and along y each a standard normal number times
  ``drift_um`` x ``motion``. With ``drift_even`` above 0 the numbers of a volume are
  evened first: they are laid under a Gaussian of that sigma along the B-scans, wrapped
  at the ends of the volume, and divided by their root mean square, so that steps that
  follow each other are alike and as long as the preset says. A B-scan has the
  displacement of the one before it, less the share ``drift_back`` of that displacement,
  and its step. Of this walk, which begins at the first B-scan, the mean over the volume
  is taken away: a drift moves no volume as a whole. It is added to what the events
  displace. In a scan with a drift nearly every B-scan is displaced, and none has a line
  for it.
- *The seams.* With ``seam_rate`` above 0 the eye makes a step of its own at a few B-scans of
  a volume. A seam begins at a B-scan with the probability ``seam_rate`` x ``motion`` over the
  number of B-scans, which is 1 at the most, and the B-scan after it has one as well with the
  probability ``seam_again``. The step is a normal number along x and one along y, with the
  standard deviations ``seam_um`` x ``motion``. The B-scans after it have that displacement as
  well, less the share ``drift_back`` of it from one to the next, and add up what they get
  from every seam before them. Less its mean over the volume this is added to the displacement
  of the B-scans. So a seam has no line, and what runs across the B-scans is broken there: the
  two sides of the picture do not meet. (The labels join the two sides where the step is
  shorter than the distance between two A-scans, as they do with a step of the drift.)
- *Blinks.* The first volume of a scan has ``blinks`` bands of B-scans without signal,
  each a whole number of B-scans from ``blink_lines`` long, from a B-scan that has four
  or more B-scans after it. The second volume has none.

**Strips** (:func:`strips`, :func:`strips_drawn`). A device that merges two volumes
lays them over each other, and where that fails a run of lines of the merged picture is
displaced in both volumes alike. Along the rows and along the columns a picture has a
Poisson number of such strips with the mean ``strip_rate`` x ``motion`` of that axis,
each with a step and a hold as an event has them and without a line. On such a device
the displaced B-scans of an event lie as a ghost at half weight over the same lines of
the other volume, which are where they belong; a strip is displaced as a whole and has
a break at each of its ends.

**One convention for a displacement** (:func:`shifts`). A step, an offset and a strip
are displacements (dx, dy) in um in the frame of the eye: x towards the right of a
picture, y towards its top. The A-scan in row i and column j of a volume is displaced
by the sum, in um, of the offset of its B-scan (B-scan i of the first volume, B-scan j
of the second), of the strip of row i and of the strip of column j. Each of the two
numbers of the sum is divided by the size of a fine pixel, rounded to a whole number
with ``numpy.rint`` and then limited to the reach of the scan. With (sx, sy) that
shift, an A-scan whose own place on the fine grid is row r and column c reads every
map of the fine grid at column c + sx and row r - sy: a positive dy reads towards the
top of the picture, which is a smaller row. ``shifts`` gives the shift of every A-scan
of a volume as one array of whole numbers, and whatever reads a map through a
displacement takes that array and nothing else of a plan. So the steps of a drift that
the A-scans read are not those of the plan: rounded to whole fine pixels, the step from
one B-scan to the next has the root mean square sqrt(step^2 + pixel^2 / 6) for a step of
0.4 fine pixels or more, and less than that formula for a shorter one, down to nothing.
With a fine pixel of 2.5 um a nominal scan under a drift of 2.0 um reads steps of 2.25 um
where the plan has 2.00 um, 1.42 um where half the ``motion`` plans 1.00 um, and 1.00 um
at a quarter, where the plan has 0.50 um.

**The reach** (:func:`reach_px`). The fine grid of a scene ends eight A-scans beyond the
field, and beyond it a beam finds nothing. A displaced A-scan must still have all of its
beam on the grid, so the shift along an axis is limited to the fine pixels beside the
field less the fine pixels over which the beam of the scan is laid, and to 24 at the
most. In focus that is 24 for the six presets with a beam of 8.6 um;
``plex_3mm_matched`` and ``plex_3mm_export`` have beams of their own, and their reach
follows from them by the same rule: 23 in focus. A scan that is out of focus has a wider
beam and a shorter reach. How far the beam is laid is asked of the step that lays it
(``acquire.cell_under_beam``) and not computed a second time here: a width that falls a
hair beside a whole number of fine pixels would otherwise be one reach here and another
there.

**Bright lines** (:func:`texture`, :func:`rise`). Movement between the repeats of a
B-scan makes static tissue look like flow: along such a line every value below that of
free flow rises towards it by a share. The share is the strength of the bright line of
the B-scan and its raise together, times a texture that differs from A-scan to A-scan
(a log-normal number of mean 1 with a coefficient of variation of 0.35), cut to 0 to
1, as the mean over the volumes: a line of one of two merged volumes shows at half
strength.

**What a seed fixes.** Every part has a generator of its own
(:func:`~vivarium_eye_vessels.octa.randomise.generator`), by the stream and the key of the
part: the events of a volume ``plan`` (volume, 0), its raises ``plan`` (volume, 1), the blinks
``plan`` (0, 2), its drift ``plan`` (volume, 3), its seams ``plan`` (volume, 4), the strips of
an axis ``strips`` (0, axis) and the texture of a volume ``texture`` (volume, 0). Each takes
uniform or standard normal numbers by calls of a fixed size, and a part that a preset does not
have takes none. The events take one number for their count and then eight for each event, in
this order: the B-scan, the kind of line, the strength, the gain, whether the line is two
B-scans wide, the step along x, the step along y, and the hold. Each is drawn whether it is
used or not. The raises take two numbers for every B-scan (whether it is raised, and by how
much), the drift two for every B-scan (its step along x and along y), the seams four for every
B-scan (whether one begins there, whether it has one after that of the B-scan before it, and
the step along x and along y), a blink two (its start and its length), the strips of an axis
one for their count and four for each strip. A count is read from its uniform number by the
upper tail of the Poisson law: it is above k where the number is below the probability of more
than k. So the scan of a seed is one scan at every ``motion``: the events of a smaller setting
are the first events of a larger one, on the same B-scans, with steps that are smaller by the
ratio of the two; the drift of a smaller setting is that of a larger one, smaller by the same
ratio in the plan, and by less in what the A-scans read, which are displaced by whole fine
pixels; the seams of a smaller setting are among those of a larger one, with steps that are
smaller by that ratio; the B-scans that are raised at a smaller setting are raised at a larger
one, by the same amount; and neither the blinks nor the strips of the other axis move
anything. The events, the raises and the blinks of a seed are the same with a drift and seams
and without, and its drift the same with seams and without.

**What is refused.** These functions are steps behind the door of an acquisition and
trust what they are given, but for what would give a wrong plan without a word or take
memory without bound, each with a ``ValueError`` that names it: a ``motion`` that is no
finite number of 0 or more; a number of the record ``Motion`` with which no plan can be
drawn (a rate, an offset, a mean or a drift below 0, a share outside 0 to 1, a pair
whose greater value comes first); a setting with which a scan would have, on average,
more events, seams or strips than lines, or more blinks than B-scans, since what is drawn
for it would have no bound, or be no scan; a drift or a seam that no reach could hold, with
a step that is longer than an A-scan of the preset may be displaced, or in one scan longer
than the field is wide; a volume that is neither 0 nor 1; arrays of another shape than the
grid has; and a displacement that is not finite.

Lengths are um unless a name ends in ``_px``, which here are fine pixels.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from numbers import Integral, Real
from typing import Any

import numpy as np
from scipy import ndimage
from scipy.signal import lfilter
from scipy.special import pdtrc

from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.presets import Preset
from vivarium_eye_vessels.octa.randomise import _within, generator
from vivarium_eye_vessels.octa.scene import A_SCANS_BEYOND, FINE_PER_A_SCAN, Cell, Grid

# No A-scan is displaced by more fine pixels than this along an axis, however narrow
# the beam of its scan.
_MOST_SHIFT_PX = 24
# The fine pixels of a scene beside its field, on every side. The beam step is asked
# how far it lays a beam whose sigma is below that, on a grid with room for a filter
# that ends this many sigmas from its centre.
_BESIDE_THE_FIELD_PX = FINE_PER_A_SCAN * A_SCANS_BEYOND
_ROOM_IN_SIGMAS = 4
# An event begins no nearer to either end of a volume than this many B-scans, and a
# blink at least this many B-scans before its end.
_FROM_AN_END = 2
_BLINK_BEFORE_THE_END = 4
# A volume with fewer B-scans has none on which an event or a blink could begin.
_FEWEST_LINES = 5
# The share of the events whose line covers two B-scans.
_TWO_LINES = 1.0 / 6.0
# The texture of a bright line from A-scan to A-scan: its coefficient of variation.
_TEXTURE_CV = 0.35
# The index in the key of each of the five generators of a plan.
_EVENTS, _RAISES, _BLINKS, _DRIFT, _SEAMS = 0, 1, 2, 3, 4
# The uniform numbers of one event, of one strip and of one blink.
_OF_AN_EVENT, _OF_A_STRIP, _OF_A_BLINK = 8, 4, 2
# The fields of a plan that hold a number for every B-scan, with what each holds.
_OF_EVERY_LINE = {"bright": "a strength", "gain": "a gain", "rise": "a raise"}


# ----------------------------------------------------------------------------
# the plan of one volume
# ----------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Plan:
    """What the movement of the eye leaves in one volume of a scan, B-scan by B-scan.

    ``offset_um`` is the displacement of every B-scan, along x and along y, in the frame of
    the eye, by its events, by the drift of the eye and by its seams together: an array of the
    shape (B-scans, 2). ``bright`` is the strength of the bright line of each B-scan, 0 where
    it has none; ``gain`` the gain of its dark line, 1 where it has none; ``rise`` its small
    raise; and ``blink`` says whether a blink took it. ``events`` is what was drawn, event by
    event, for the record of a shot: the first B-scan of the event (``line``), the ``kind`` of
    its line ("bright", "dark" or "none"), the ``strength`` of a bright line (else 0), the
    ``gain`` of a dark one (else 1), the B-scans that the line covers (``width``: 1 or 2, and
    0 without a line), the step of the eye (``step_um``: along x, along y) and the B-scans for
    which it is held (``hold``). ``blinks`` lists the blinks alike: the first B-scan of each
    (``line``) and how many it was drawn to cover (``lines``). The arrays are what the events
    and the blinks say, B-scan by B-scan, with the raises, the drift and the seams, which no
    list names; a band that is drawn beyond the last B-scan ends there.

    A plan cannot be changed: its arrays are copies that cannot be written to.
    ``ValueError`` is raised for an array of another shape or kind than the field
    holds, and for a number that is not finite.
    """

    offset_um: np.ndarray
    bright: np.ndarray
    gain: np.ndarray
    rise: np.ndarray
    blink: np.ndarray
    events: tuple[dict[str, Any], ...]
    blinks: tuple[dict[str, Any], ...] = ()

    def __post_init__(self) -> None:
        offset = _settled("offset_um", self.offset_um, "f", "a displacement along x and y")
        if offset.ndim != 2 or offset.shape[1] != 2:
            raise ValueError(
                "Field 'offset_um' of a Plan takes an array of the shape (B-scans, 2), "
                f"a displacement along x and along y for every B-scan; got {offset.shape}."
            )
        lines = (len(offset),)
        arrays = {"offset_um": offset}
        for name, holds in _OF_EVERY_LINE.items():
            arrays[name] = _settled(name, getattr(self, name), "f", holds, lines)
        arrays["blink"] = _settled("blink", self.blink, "b", "True or False", lines)
        for name, array in arrays.items():
            object.__setattr__(self, name, array)
        for name in ("events", "blinks"):
            object.__setattr__(self, name, tuple(dict(one) for one in getattr(self, name)))

    def __repr__(self) -> str:
        return (
            f"Plan(b_scans={len(self.bright)}, events={len(self.events)}, "
            f"blinks={len(self.blinks)})"
        )


def _settled(
    name: str, value: Any, kind: str, holds: str, shape: tuple[int, ...] | None = None
) -> np.ndarray:
    """An array of a plan as the plan keeps it: a copy that cannot be written to, of
    numbers (``kind`` "f") or of truth values ("b"), with the shape of the field."""
    array = np.asarray(value)
    kinds = "fiu" if kind == "f" else "b"
    if array.dtype.kind not in kinds or (shape is not None and array.shape != shape):
        expected = "" if shape is None else f" of the shape {shape}"
        raise ValueError(
            f"Field {name!r} of a Plan takes an array{expected} with {holds} for every "
            f"B-scan; got one of the shape {array.shape} and the type {array.dtype}."
        )
    kept = array.astype(np.float64 if kind == "f" else np.bool_)
    if kind == "f" and not np.isfinite(kept).all():
        raise ValueError(f"Field {name!r} of a Plan takes finite numbers; got {value!r}.")
    kept.setflags(write=False)
    return kept


def reach_px(preset: Preset, beam_fwhm_um: float) -> int:
    """How far an A-scan of a scan with a beam of the width ``beam_fwhm_um`` (um, full
    width at half maximum) may be displaced along an axis, in fine pixels.

    The fine grid of a scene reaches ``A_SCANS_BEYOND`` A-scans beyond the field, and
    the beam of a displaced A-scan has to lie on it: the reach is the fine pixels beside
    the field less those over which the beam is laid to either side of its centre, 24 at
    the most and 0 at the least. The six presets with a beam of 8.6 um have 24 in focus
    and 17, 21, 16, 23, 17 and 19 with a defocus of 20 um. ``plex_3mm_matched`` and
    ``plex_3mm_export`` have beams of their own, and their reach follows from those: of
    two beams on one scan pattern the wider has no longer reach. How far the beam is
    laid is asked of the step that lays it, with the sigmas that it is given
    (``acquire.beam_sigmas_px``, ``acquire.cell_under_beam``). A beam so wide that it
    ends beyond the grid wherever it stands has the reach 0.
    """
    beside_the_beam = _BESIDE_THE_FIELD_PX - _end_of_the_beam_px(preset, beam_fwhm_um)
    return max(0, min(_MOST_SHIFT_PX, beside_the_beam))


def _end_of_the_beam_px(preset: Preset, beam_fwhm_um: float) -> int:
    """How many fine pixels to either side of its centre the beam step lays the beam of
    a scan: the end of its filter along the axis on which that lies furthest out.

    The step is given one fine pixel of lumen, and the furthest fine pixel in which it
    still finds lumen under the beam is as far as it lays the beam. It is not asked
    about a beam whose sigma is as wide as the fine grid beyond a field: such a beam
    ends beyond that grid, and the answer is the width of the grid there."""
    # The acquisition is loaded here, where it is asked, so that it may load this module.
    from vivarium_eye_vessels.octa import acquire

    sigma_px = acquire.beam_sigmas_px(preset, beam_fwhm_um)
    if not max(sigma_px) < _BESIDE_THE_FIELD_PX:
        return _BESIDE_THE_FIELD_PX
    room = _ROOM_IN_SIGMAS * _BESIDE_THE_FIELD_PX
    cover = np.zeros((2 * room + 1, 2 * room + 1), dtype=np.uint8)
    cover[room, room] = raster.COVER_FULL
    one_pixel = Cell(cover, cover, np.zeros_like(cover))
    _, lumen, _ = acquire.cell_under_beam(one_pixel, sigma_px, 1.0)
    return int(np.abs(np.argwhere(lumen > 0) - room).max())


def plan(preset: Preset, seed: int, volume: int, motion: float, blinks: int) -> Plan:
    """The plan of one volume of the scan of a seed: its events, its raises, the drift of
    the eye, its seams and, in the first volume, its blinks, by the numbers of
    ``preset.motion``.

    ``volume`` is 0 for the volume whose B-scans are the rows of a picture and 1 for the one
    whose B-scans are its columns. ``motion`` is the setting of the scan, a factor on the
    rates of the events and of the seams, on their steps, on the share of B-scans that are
    raised and on the steps of the drift; ``blinks`` is the number of blinks of the scan,
    which lie in volume 0. The same call gives the same plan, and the plan of a smaller
    ``motion`` is the first part of the plan of a larger one, as the head of the module says.

    ``ValueError`` is raised for what is no seed, for a volume that is neither 0 nor
    1, for a ``motion`` that is no finite number of 0 or more, for ``blinks`` that are
    no whole number of 0 or more, for a number of ``preset.motion`` with which no plan
    can be drawn, for a setting with which the volume would have more events or blinks than
    B-scans, and for one with which the eye would drift or step further from one B-scan to
    the next than the field is wide.
    """
    _check_volume(volume)
    amount = _amount(motion)
    _check_numbers(preset)
    of = preset.motion
    lines = _lines(preset, volume)
    mean = _mean_count(of.event_rate * amount, lines, preset, "event_rate", "events")
    bands = _whole_count(blinks, lines, preset)
    drift_um = _step_in_the_field(preset, of.drift_um, amount, "drift", "drift_um")
    seams = min(of.seam_rate * amount / lines, 1.0)
    seam_um = tuple(
        _step_in_the_field(preset, along, amount, "step", "seam_um") for along in of.seam_um
    )

    rng = generator(seed, "plan", volume, _EVENTS)
    offset, bright, gain = np.zeros((lines, 2)), np.zeros(lines), np.ones(lines)
    events: list[dict[str, Any]] = []
    for _ in range(_count(float(rng.random()), mean)):
        at, line_kind, of_strength, of_gain, wide, along_x, along_y, held = (
            float(number) for number in rng.random(_OF_AN_EVENT)
        )
        line = _whole(at, _FROM_AN_END, lines - 2 * _FROM_AN_END)
        kind = "none"
        if line_kind < of.bright_share:
            kind = "bright"
        elif line_kind < of.bright_share + of.dark_share:
            kind = "dark"
        # what an event has not is as if there were no line: no strength, the gain 1
        strength = _within(of.bright_strength, of_strength) if kind == "bright" else 0.0
        dimmed = _within(of.dark_gain, of_gain) if kind == "dark" else 1.0
        width = 0 if kind == "none" else 2 if wide < _TWO_LINES else 1
        step = _step_um(along_x, along_y, of.offset_um * amount)
        hold = _whole(held, of.hold_lines[0], of.hold_lines[1] - of.hold_lines[0] + 1)
        offset[line : line + hold] += step
        covered = slice(line, line + width)
        bright[covered] = np.maximum(bright[covered], strength)
        gain[covered] *= dimmed
        events.append(
            {
                "line": line,
                "kind": kind,
                "strength": strength,
                "gain": dimmed,
                "width": width,
                "step_um": step,
                "hold": hold,
            }
        )

    drawn = generator(seed, "plan", volume, _RAISES).random((lines, 2))
    is_raised = drawn[:, 0] < min(of.raise_share * amount, 1.0)
    raised = np.where(is_raised, of.raise_mean * -np.log1p(-drawn[:, 1]), 0.0)

    blink = np.zeros(lines, dtype=bool)
    taken: list[dict[str, Any]] = []
    if volume == 0 and bands:
        rng = generator(seed, "plan", 0, _BLINKS)
        least, most = of.blink_lines
        for _ in range(bands):
            start, length = (float(number) for number in rng.random(_OF_A_BLINK))
            line = _whole(start, 0, lines - _BLINK_BEFORE_THE_END)
            count = _whole(length, least, most - least + 1)
            blink[line : line + count] = True
            taken.append({"line": line, "lines": count})
    if drift_um > 0:
        offset += _drifted(seed, volume, lines, drift_um, of.drift_even, of.drift_back)
    if seams > 0:
        offset += _seamed(seed, volume, lines, seams, of.seam_again, seam_um, of.drift_back)
    return Plan(offset, bright, gain, raised, blink, tuple(events), tuple(taken))


def _drifted(
    seed: int, volume: int, lines: int, step_um: float, even: float, back: float
) -> np.ndarray:
    """How far the drift of the eye displaces every B-scan of a volume, um along x and
    along y: the walk of the head of the module, with steps of ``step_um``, root mean
    square, that are evened over ``even`` B-scans and with the share ``back`` of the
    displacement taken away from one B-scan to the next, less its mean over the volume."""
    steps = generator(seed, "plan", volume, _DRIFT).standard_normal((lines, 2))
    if even > 0:
        with np.errstate(under="ignore"):
            steps = ndimage.gaussian_filter(steps, (even, 0.0), mode="wrap")
        steps /= np.sqrt((steps * steps).mean(axis=0))
    steps[0] = 0.0
    walk = lfilter([step_um], [1.0, back - 1.0], steps, axis=0)
    return walk - walk.mean(axis=0)


def _seamed(
    seed: int,
    volume: int,
    lines: int,
    share: float,
    again: float,
    step_um: tuple[float, float],
    back: float,
) -> np.ndarray:
    """How far the seams displace every B-scan of a volume, um along x and along y: a step
    with the standard deviations ``step_um`` at the ``share`` of the B-scans, at which a seam
    begins, and at the share ``again`` of those that follow them, held from then on but for
    the share ``back`` that is taken away from one B-scan to the next, less the mean over the
    volume. At the first B-scan the walk begins: there is none before it to step from."""
    rng = generator(seed, "plan", volume, _SEAMS)
    drawn, normals = rng.random((lines, 2)), rng.standard_normal((lines, 2))
    at = drawn[:, 0] < share
    at[1:] |= at[:-1] & (drawn[1:, 1] < again)
    with np.errstate(under="ignore"):
        steps = at[:, None] * normals * np.array(step_um)
    steps[0] = 0.0
    walk = lfilter([1.0], [1.0, back - 1.0], steps, axis=0)
    return walk - walk.mean(axis=0)


# ----------------------------------------------------------------------------
# the strips of the merged picture
# ----------------------------------------------------------------------------
def strips_drawn(preset: Preset, seed: int, motion: float) -> tuple[dict[str, Any], ...]:
    """The strips of the merged picture of the scan of a seed as they were drawn, for
    the record of a shot: first those along the rows, then those along the columns.

    Each is given by its ``axis`` (0: a run of rows, 1: a run of columns), the first
    line of the run (``line``), the step by which the run is displaced (``step_um``:
    along x, along y) and the lines that the run has (``hold``). ``ValueError`` is
    raised as by :func:`plan`.
    """
    amount = _amount(motion)
    _check_numbers(preset)
    of = preset.motion
    drawn: list[dict[str, Any]] = []
    for axis in (0, 1):
        lines = _lines(preset, axis)
        mean = _mean_count(
            of.strip_rate[axis] * amount, lines, preset, "strip_rate", "strips"
        )
        rng = generator(seed, "strips", 0, axis)
        for _ in range(_count(float(rng.random()), mean)):
            at, along_x, along_y, held = (float(number) for number in rng.random(_OF_A_STRIP))
            drawn.append(
                {
                    "axis": axis,
                    "line": _whole(at, _FROM_AN_END, lines - 2 * _FROM_AN_END),
                    "step_um": _step_um(along_x, along_y, of.offset_um * amount),
                    "hold": _whole(
                        held, of.hold_lines[0], of.hold_lines[1] - of.hold_lines[0] + 1
                    ),
                }
            )
    return tuple(drawn)


def strips(preset: Preset, seed: int, motion: float) -> tuple[np.ndarray, np.ndarray]:
    """The displacement of every row and of every column of the merged picture of the
    scan of a seed by its strips: two arrays of the shape (lines, 2), um along x and
    along y, the first for the rows and the second for the columns.

    A line that lies in no strip has (0, 0), and strips that share a line add. The
    arrays are what :func:`strips_drawn` says, line by line. A preset with a
    ``strip_rate`` of (0, 0), as a device with one volume has it, gives two arrays of
    zeros.
    """
    drawn = strips_drawn(preset, seed, motion)
    of_axis = [np.zeros((_lines(preset, axis), 2)) for axis in (0, 1)]
    for strip in drawn:
        first = strip["line"]
        of_axis[strip["axis"]][first : first + strip["hold"]] += strip["step_um"]
    return of_axis[0], of_axis[1]


# ----------------------------------------------------------------------------
# the shift of every A-scan
# ----------------------------------------------------------------------------
def shifts(
    grid: Grid,
    volume: int,
    offset_um: np.ndarray,
    strips: tuple[np.ndarray, np.ndarray],
    reach: int,
) -> tuple[np.ndarray, np.ndarray]:
    """The shift of every A-scan of a volume, in whole fine pixels, and whether the
    reach cut it.

    ``offset_um`` is the displacement of every B-scan of the volume (``Plan.offset_um``)
    and ``strips`` that of every row and of every column of the merged picture
    (:func:`strips`); ``reach`` is the most fine pixels by which an A-scan may be
    displaced along an axis (:func:`reach_px`).

    The first array has the shape (rows, columns, 2) and holds, as 64-bit whole
    numbers, the shift along x and the shift along y of the A-scan in row i and column
    j. The offset of its B-scan (i in volume 0, j in volume 1), the strip of row i and
    the strip of column j are added in um; each of the two sums is divided by the size
    of a fine pixel of the grid and rounded with ``numpy.rint``, which takes a half to
    the even number; and what lies beyond the reach is set to the reach. The A-scan
    reads a map of the fine grid at the fine column c + sx and the fine row r - sy,
    with (sx, sy) its shift and (r, c) its own place. The second array has the shape
    (rows, columns) and is True where the reach cut the shift of an A-scan along
    either axis.

    ``ValueError`` is raised for a volume that is neither 0 nor 1, for an array that
    has not a displacement along x and y for every line of the grid, for a displacement
    that is not finite, and for a reach that is no whole number of 0 or more.
    """
    _check_volume(volume)
    lines = grid.a_scans
    if not isinstance(strips, (tuple, list)) or len(strips) != 2:
        raise ValueError(
            "strips takes two arrays, the displacement of every row and of every column "
            f"of the merged picture (motion.strips); got {strips!r}."
        )
    given = {"offset_um": offset_um, "strips[0]": strips[0], "strips[1]": strips[1]}
    for name, value in given.items():
        array = np.asarray(value)
        if array.shape != (lines, 2) or array.dtype.kind not in "fiu":
            raise ValueError(
                f"{name} takes an array of the shape ({lines}, 2), a displacement along x "
                "and along y in um for every line of the grid; got one of the shape "
                f"{array.shape} and the type {array.dtype}."
            )
    if not _is_whole(reach) or reach < 0:
        raise ValueError(
            "The reach of a displacement is a whole number of fine pixels, 0 or more; "
            f"got {reach!r}."
        )
    of_b_scan, of_row, of_column = (
        np.asarray(value, dtype=np.float64) for value in given.values()
    )
    along = of_b_scan[:, None, :] if volume == 0 else of_b_scan[None, :, :]
    with np.errstate(over="ignore", invalid="ignore"):
        total_um = along + of_row[:, None, :] + of_column[None, :, :]
    if not np.isfinite(total_um).all():
        raise ValueError(
            "The displacement of an A-scan, the offset of its B-scan and its two strips "
            "together, is a finite number of um along x and along y."
        )
    asked = np.rint(total_um / grid.fine_um)
    taken = np.clip(asked, -reach, reach)
    return taken.astype(np.int64), (taken != asked).any(axis=-1)


# ----------------------------------------------------------------------------
# bright lines
# ----------------------------------------------------------------------------
def texture(shape: tuple[int, int], seed: int, volume: int) -> np.ndarray:
    """The texture of the bright lines of one volume of the scan of a seed: for every
    A-scan of a picture of the ``shape`` (rows, columns) a log-normal number of mean 1
    with a coefficient of variation of 0.35, independent of every other.

    The numbers are those of the generator of the stream ``texture`` for the volume.
    ``ValueError`` is raised for what is no seed and for a volume that is neither 0
    nor 1.
    """
    _check_volume(volume)
    sd = math.sqrt(math.log(1.0 + _TEXTURE_CV * _TEXTURE_CV))
    normals = generator(seed, "texture", volume, 0).standard_normal(shape)
    return np.exp(sd * normals - 0.5 * sd * sd)


def rise(plans: Sequence[Plan], textures: Sequence[np.ndarray]) -> np.ndarray:
    """How far the bright lines of a scan raise every A-scan towards free flow, as a
    share from 0 to 1 on the grid of the picture.

    ``plans`` are the plans of the volumes of the scan, the first volume first, and
    ``textures`` the texture of each (:func:`texture`). In a volume the share of a
    B-scan is the strength of its bright line and its raise together, times the
    texture at each of its A-scans, cut to 0 to 1; the B-scans of the first volume are
    the rows of the picture and those of the second its columns. The result is the
    mean over the volumes, so that a line of one of two volumes has half its strength.
    A value v of a picture below that of free flow, g, becomes v + share x (g - v).
    A blink is not looked at here: whoever raises a picture leaves out the B-scans
    that a blink took.

    ``ValueError`` is raised for other than one or two plans, each with its texture,
    and for a texture that has not the B-scans of its plan along the axis of its
    volume.
    """
    if len(plans) not in (1, 2) or len(textures) != len(plans):
        raise ValueError(
            "A scan has one volume or two, each with a plan and a texture; got "
            f"{len(plans)} plans and {len(textures)} textures."
        )
    shape = np.shape(textures[0])
    total = np.zeros(shape)
    for volume, (of_volume, grain) in enumerate(zip(plans, textures)):
        if not isinstance(of_volume, Plan):
            raise ValueError(
                f"The plan of a volume is a Plan (motion.plan); got {of_volume!r}."
            )
        of_line = of_volume.bright + of_volume.rise
        if len(shape) != 2 or np.shape(grain) != shape or shape[volume] != len(of_line):
            raise ValueError(
                f"The texture of volume {volume} takes the shape (rows, columns) of the "
                f"picture, with the {len(of_line)} B-scans of its plan along axis "
                f"{volume}; got {np.shape(grain)} beside {shape}."
            )
        along = of_line[:, None] if volume == 0 else of_line[None, :]
        total += np.clip(along * grain, 0.0, 1.0)
    return total / len(plans)


# ----------------------------------------------------------------------------
# what a plan is drawn with
# ----------------------------------------------------------------------------
def _lines(preset: Preset, axis: int) -> int:
    """The lines of a picture of a preset along an axis: its rows (0), which are the
    B-scans of the first volume, or its columns (1), the B-scans of the second."""
    return preset.b_scans if axis == 0 else preset.a_scans


def _is_whole(value: Any) -> bool:
    """Whether a value is a whole number, which a truth value is not."""
    return isinstance(value, Integral) and not isinstance(value, (bool, np.bool_))


def _check_volume(volume: Any) -> None:
    if not _is_whole(volume) or volume not in (0, 1):
        raise ValueError(f"A scan has the volumes 0 and 1; got {volume!r}.")


def _amount(motion: Any) -> float:
    """The motion setting of a scan as a number: a factor of 0 or more."""
    is_number = isinstance(motion, Real) and not isinstance(motion, (bool, np.bool_))
    try:
        amount = float(motion) if is_number else math.nan
    except OverflowError:
        amount = math.inf
    if not math.isfinite(amount) or amount < 0:
        raise ValueError(
            "The motion of a scan is a factor on the rates and the steps of its preset, a "
            f"finite number of 0 or more; got motion = {motion!r}."
        )
    return amount


def _check_numbers(preset: Preset) -> None:
    """Refuse a number of the motion of a preset with which no plan can be drawn."""
    of = preset.motion
    share, least = "a share from 0 to 1", "0 or more"
    pair = "a least and a greatest value of 0 or more, the least first"
    lines = min(preset.a_scans, preset.b_scans)
    pitch_um = 1000.0 * preset.field_mm / max(preset.a_scans, 1)
    most_um = _MOST_SHIFT_PX * pitch_um / FINE_PER_A_SCAN
    step = f"a step of 0 to {most_um:g} um, as far as its A-scans may be displaced"
    steps = f"two steps of 0 to {most_um:g} um, as far as its A-scans may be displaced"
    fields = [
        ("event_rate", of.event_rate >= 0, least),
        ("strip_rate", min(of.strip_rate) >= 0, "two rates of 0 or more"),
        ("bright_share", 0 <= of.bright_share <= 1, share),
        ("dark_share", 0 <= of.dark_share <= 1, share),
        ("offset_um", of.offset_um >= 0, least),
        ("raise_share", 0 <= of.raise_share <= 1, share),
        ("raise_mean", of.raise_mean >= 0, least),
        ("drift_um", 0 <= of.drift_um <= most_um, step),
        ("drift_even", of.drift_even >= 0, least),
        ("drift_back", 0 <= of.drift_back <= 1, share),
        ("seam_rate", 0 <= of.seam_rate <= lines, f"0 to {lines} seams, one a B-scan"),
        ("seam_um", 0 <= min(of.seam_um) and max(of.seam_um) <= most_um, steps),
        ("seam_again", 0 <= of.seam_again <= 1, share),
    ]
    for name in ("bright_strength", "dark_gain", "hold_lines", "blink_lines"):
        low, high = getattr(of, name)
        fields.append((name, 0 <= low <= high, pair))
    for name, fits, takes in fields:
        if not fits:
            raise ValueError(
                f"Field 'motion.{name}' of the preset {preset.name!r} is "
                f"{getattr(of, name)!r}; a scan plan takes {takes}."
            )


def _mean_count(mean: float, lines: int, preset: Preset, rate: str, things: str) -> float:
    """The mean number of events or strips along the ``lines`` of a scan, unless a scan
    cannot have so many: more than one for every line, on average, is no scan, and the
    count of what is drawn for it would have no bound."""
    if mean > lines:
        raise ValueError(
            f"With this motion the preset {preset.name!r} would have {mean:g} {things} on "
            f"its {lines} lines, on average (motion.{rate} x motion): a scan plan takes "
            "one for every line at the most."
        )
    if mean > 0 and lines < _FEWEST_LINES:
        raise ValueError(_too_few_lines(preset, lines))
    return mean


def _step_in_the_field(
    preset: Preset, of_preset_um: float, amount: float, does: str, name: str
) -> float:
    """The step of the drift of a scan from one B-scan to the next, or that of a seam, um,
    root mean square along an axis: that of the preset, ``of_preset_um``, times the motion
    of the scan. ``does`` is what the eye does by it and ``name`` its field. A step that is
    longer than the field is wide is refused: that is no scan of the field. No scan that the
    randomiser can draw of one of the presets of the package comes to that, whatever step the
    preset is given."""
    step_um = of_preset_um * amount
    if step_um > 1000.0 * preset.field_mm:
        raise ValueError(
            f"With this motion the eye would {does} by {step_um:g} um from one B-scan of the "
            f"preset {preset.name!r} to the next (motion.{name} x motion), further than its "
            f"field of {preset.field_mm:g} mm is wide."
        )
    return step_um


def _whole_count(blinks: Any, lines: int, preset: Preset) -> int:
    """The blinks of a scan as a whole number, of which a volume has no more than
    B-scans."""
    if not _is_whole(blinks) or not 0 <= blinks <= lines:
        raise ValueError(
            "The blinks of a scan are a whole number of 0 or more, one for every B-scan "
            f"at the most ({lines} for the preset {preset.name!r}); got blinks = {blinks!r}."
        )
    if blinks and lines < _FEWEST_LINES:
        raise ValueError(_too_few_lines(preset, lines))
    return int(blinks)


def _too_few_lines(preset: Preset, lines: int) -> str:
    return (
        f"The pattern of the preset {preset.name!r} has {lines} lines (a_scans, b_scans): "
        f"an event, a strip and a blink need {_FEWEST_LINES} or more to begin on one."
    )


def _count(uniform: float, mean: float) -> int:
    """The Poisson number of a mean, read from one uniform number by the upper tail of
    its law: it is above k where the number is below the probability of more than k.
    So the count of a larger mean is never the smaller one."""
    count = 0
    with np.errstate(all="ignore"):
        while uniform < float(pdtrc(count, mean)):
            count += 1
    return count


def _whole(uniform: float, least: int, count: int) -> int:
    """The whole number at a uniform number of 0 to 1 among ``count`` numbers from
    ``least`` up, each as likely as any other."""
    return least + min(int(uniform * count), count - 1)


def _step_um(along_x: float, along_y: float, most_um: float) -> tuple[float, float]:
    """A step of the eye from two uniform numbers of 0 to 1: along each axis a
    displacement between minus and plus ``most_um``."""
    return (2.0 * along_x - 1.0) * most_um, (2.0 * along_y - 1.0) * most_um
