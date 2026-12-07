"""The checks C1 to C4 on a signal volume of experiment 3D-1 (protocol, 2.7).

    found = run(made, klass)          # all four on a scan of ``volumes.scan``
    found["C1"]["passes"], found["C1"]["largest_correlation_of_grain"]

Each check takes the parts of a volume as arrays (sample, row, column) and returns its
numbers and whether the volume passes by the limits of the protocol. The limits stand in
the table of the volume maker (``families.json``, ``checks``) and nowhere here. A check
looks for a shortcut that a network could learn from the depth physics of a volume and
that real scans do not have:

- C1: the tail in two neighbouring samples is one picture.
- C2: the noise of the samples of a zone is one pattern; and the largest noise over a
  zone is no longer the noise of the instrument's picture.
- C3: a sample holds no noise at all.
- C4: the rule "same value in the next sample" finds the tails.

The module imports nothing of the truth; C4 is handed the class of every voxel.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import spearmanr

_TABLE_PATH = Path(__file__).resolve().with_name("families.json")


def limits(path: str | Path | None = None) -> dict[str, Any]:
    """The bounds of the checks, from the table of the volume maker."""
    with open(_TABLE_PATH if path is None else path) as handle:
        return json.load(handle)["checks"]


def _correlation(a: np.ndarray, b: np.ndarray) -> float | None:
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    if a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def _rank_correlation(a: np.ndarray, b: np.ndarray) -> float | None:
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return None
    return float(spearmanr(a, b).statistic)


def _largest(values: list[float | None]) -> float | None:
    known = [value for value in values if value is not None]
    return max(known) if known else None


def dice(a: np.ndarray, b: np.ndarray) -> float:
    """The Dice of two masks; 0 where both are empty."""
    total = int(a.sum()) + int(b.sum())
    return 2.0 * int((a & b).sum()) / total if total else 0.0


# ----------------------------------------------------------------------------
# C1
# ----------------------------------------------------------------------------
def c1(
    tail: np.ndarray,
    tail_free: np.ndarray,
    flow: np.ndarray | None = None,
    bounds: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """C1: at voxels where the tail is above 0 in two neighbouring samples, the grain
    T / t of the two correlates at most 0.95, in every pair of samples.

    Beside it, with no bound: the correlation of the tail itself, T, at the same
    voxels; and, with ``flow``, the correlation of the grain at the voxels where the
    tail stands above the flow in both samples (the copies that a volume shows). A
    pair with fewer voxels than ``least_voxels`` is not read. A volume without a tail
    passes."""
    bounds = limits() if bounds is None else bounds
    most = bounds["C1"]["most_correlation_of_grain"]
    pairs = []
    for sample in range(tail.shape[0] - 1):
        upper_t, lower_t = tail_free[sample], tail_free[sample + 1]
        both = (tail[sample] > 0) & (tail[sample + 1] > 0) & (upper_t > 0) & (lower_t > 0)
        row: dict[str, Any] = {"samples": [sample, sample + 1], "voxels": int(both.sum())}
        if row["voxels"] >= bounds["least_voxels"]:
            upper = tail[sample][both].astype(np.float64)
            lower = tail[sample + 1][both].astype(np.float64)
            row["correlation_of_grain"] = _correlation(
                upper / upper_t[both], lower / lower_t[both]
            )
            row["correlation_of_tail"] = _correlation(upper, lower)
            row["share_equal_to_1e-6_v"] = float((np.abs(upper - lower) < 1e-6).mean())
        if flow is not None:
            shows = (
                both & (tail[sample] > flow[sample]) & (tail[sample + 1] > flow[sample + 1])
            )
            row["voxels_with_tail_above_flow_in_both"] = int(shows.sum())
            if row["voxels_with_tail_above_flow_in_both"] >= bounds["least_voxels"]:
                row["correlation_of_grain_where_tail_is_above_flow"] = _correlation(
                    tail[sample][shows].astype(np.float64) / upper_t[shows],
                    tail[sample + 1][shows].astype(np.float64) / lower_t[shows],
                )
        pairs.append(row)
    of_pairs = [
        r["correlation_of_grain"] for r in pairs if r.get("correlation_of_grain") is not None
    ]
    worst = max(of_pairs) if of_pairs else None
    return {
        "check": "C1",
        "largest_correlation_of_grain": worst,
        "least_correlation_of_grain": min(of_pairs) if of_pairs else None,
        "largest_correlation_of_tail": _largest(
            [row.get("correlation_of_tail") for row in pairs]
        ),
        "largest_correlation_of_grain_where_tail_is_above_flow": _largest(
            [row.get("correlation_of_grain_where_tail_is_above_flow") for row in pairs]
        ),
        "limit": most,
        "passes": bool(worst is None or worst <= most),
        "pairs": pairs,
    }


# ----------------------------------------------------------------------------
# C2
# ----------------------------------------------------------------------------
def c2(
    noise: np.ndarray,
    zone: np.ndarray,
    zone_noise_of_chain: list[np.ndarray],
    factor: float = 1.0,
    zone_noise_asked: bool = True,
    bounds: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """C2: the noise of two neighbouring samples of one zone has a rank correlation of
    at most 0.5; and the largest noise over the samples of a zone has mean and
    standard deviation within 10 % of the chain's zone noise for the same scan.

    ``zone`` is the zone of every voxel (0 inner, 1 outer, anything else none of the
    two) and ``zone_noise_of_chain`` the chain's noise of the two zones at every
    A-scan, in V. The first half is read on all voxels of a pair that lie in one zone;
    the rank correlation at the voxels with noise above 0 in both stands beside it,
    and so does the rank correlation three samples apart. In the second half the
    noise is divided by ``factor``, the factor f of the scan (``noise_over_f`` of the
    table), cut at zero as the chain's is, and read at the A-scans where the zone
    holds the centre of a sample. With ``zone_noise_asked`` false the second half is
    printed and not asked."""
    bounds = limits() if bounds is None else bounds
    rule = bounds["C2"]
    far = int(rule["samples_apart_of_the_second_bound"])
    pairs = []
    for code in (0, 1):
        for apart in (1, far):
            for sample in range(noise.shape[0] - apart):
                inside = (zone[sample] == code) & (zone[sample + apart] == code)
                row: dict[str, Any] = {
                    "zone": code,
                    "samples": [sample, sample + apart],
                    "voxels": int(inside.sum()),
                }
                if row["voxels"] < bounds["least_voxels"]:
                    continue
                upper, lower = noise[sample][inside], noise[sample + apart][inside]
                row["rank_correlation"] = _rank_correlation(upper, lower)
                above = (upper > 0) & (lower > 0)
                row["voxels_above_0_in_both"] = int(above.sum())
                if row["voxels_above_0_in_both"] >= bounds["least_voxels"]:
                    row["rank_correlation_above_0_in_both"] = _rank_correlation(
                        upper[above], lower[above]
                    )
                pairs.append(row)

    def worst(apart: int, name: str) -> float | None:
        of_pairs = [r for r in pairs if r["samples"][1] - r["samples"][0] == apart]
        return _largest([r.get(name) for r in of_pairs])

    neighbours = worst(1, "rank_correlation")
    three_apart = worst(far, "rank_correlation")
    alike = neighbours is not None and neighbours > rule["most_rank_correlation"]
    most_three = rule["most_rank_correlation_three_apart"]
    if most_three is not None and three_apart is not None:
        alike = alike or three_apart > most_three

    over = factor if rule["noise_over_f"] else 1.0
    of_zones, within = [], True
    for code in (0, 1):
        inside = zone == code
        has = inside.any(axis=0)
        if not has.any():
            continue
        largest = np.where(inside, noise.astype(np.float64) / over, -np.inf).max(axis=0)
        largest = np.maximum(largest[has], 0.0)
        of_chain = np.asarray(zone_noise_of_chain[code], dtype=np.float64)[has]
        row = {
            "zone": code,
            "a_scans_read": int(has.sum()),
            "mean_v": float(largest.mean()),
            "sd_v": float(largest.std()),
            "mean_of_chain_v": float(of_chain.mean()),
            "sd_of_chain_v": float(of_chain.std()),
        }
        row["mean_over_chain"] = row["mean_v"] / row["mean_of_chain_v"]
        row["sd_over_chain"] = row["sd_v"] / row["sd_of_chain_v"]
        for name in ("mean_over_chain", "sd_over_chain"):
            within = within and abs(row[name] - 1.0) <= rule["zone_noise_within"]
        of_zones.append(row)
    return {
        "check": "C2",
        "largest_rank_correlation_of_neighbours": neighbours,
        "largest_rank_correlation_of_neighbours_above_0_in_both": worst(
            1, "rank_correlation_above_0_in_both"
        ),
        "largest_rank_correlation_three_apart": three_apart,
        "limit_rank_correlation": rule["most_rank_correlation"],
        "zone_noise": of_zones,
        "noise_divided_by": over,
        "zone_noise_within_limit": bool(within),
        "zone_noise_asked": bool(zone_noise_asked),
        "limit_zone_noise": rule["zone_noise_within"],
        "passes": bool(not alike and (within or not zone_noise_asked)),
        "pairs": pairs,
    }


# ----------------------------------------------------------------------------
# C3
# ----------------------------------------------------------------------------
def c3(
    noise: np.ndarray,
    zone: np.ndarray,
    signal: np.ndarray | None = None,
    bounds: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """C3: every sample has noise: the share of its voxels with noise above 0 is at
    least a quarter of that share in the fullest sample of the inner zone.

    A sample of the inner zone is one whose centre lies in the inner zone at more than
    half of the A-scans. Beside it, with no bound: the share of voxels of every sample
    whose composed ``signal`` is exactly 0; and, for the voxels below the two zones
    (``zone`` neither 0 nor 1), how many there are, the share of the last sample that
    they make, the share of them whose noise is exactly 0 and the share whose signal
    is exactly 0. These say whether the volume ends where the zones of the preset end,
    and what a stack holds below them."""
    bounds = limits() if bounds is None else bounds
    share = (noise > 0).mean(axis=(1, 2))
    inner = [s for s in range(noise.shape[0]) if (zone[s] == 0).mean() > 0.5]
    fullest = float(max(share[s] for s in inner)) if inner else float(share.max())
    least = bounds["C3"]["least_share_of_the_fullest_inner_sample"] * fullest
    below = (zone != 0) & (zone != 1)
    found: dict[str, Any] = {
        "check": "C3",
        "share_of_voxels_with_noise": [round(float(v), 4) for v in share],
        "samples_of_the_inner_zone": inner,
        "fullest_inner_sample": fullest,
        "least_share_asked": least,
        "least_share_found": float(share.min()),
        "samples_that_fail": [int(s) for s in np.flatnonzero(share < least)],
        "passes": bool((share >= least).all()),
        "voxels_below_the_zones": int(below.sum()),
        "share_of_the_last_sample_below_the_zones": float(below[-1].mean()),
        "share_of_voxels_below_the_zones_by_sample": [
            round(float(v), 4) for v in below.mean(axis=(1, 2))
        ],
    }
    if below.any():
        found["below_the_zones_share_with_noise_exactly_0"] = float(
            (noise[below] == 0).mean()
        )
    if signal is not None:
        found["share_of_voxels_exactly_0_in_the_signal"] = [
            round(float(v), 4) for v in (signal == 0).mean(axis=(1, 2))
        ]
        if below.any():
            found["below_the_zones_share_with_signal_exactly_0"] = float(
                (signal[below] == 0).mean()
            )
    return found


# ----------------------------------------------------------------------------
# C4
# ----------------------------------------------------------------------------
def same_as_next(signal: np.ndarray, within: float, least_value: float) -> np.ndarray:
    """The rule of one line: a voxel is marked when the sample below it has the same
    value to within ``within`` of its own. With ``least_value`` above 0 its own value
    must be above that as well; with 0 two exact zeros are the same value and are
    marked. The last sample has no sample below and is never marked."""
    marks = np.zeros(signal.shape, dtype=bool)
    upper = signal[:-1].astype(np.float64)
    lower = signal[1:].astype(np.float64)
    marks[:-1] = np.abs(lower - upper) <= within * np.abs(upper)
    if least_value > 0:
        marks[:-1] &= upper > least_value
    return marks


def lumen_dice(marks: np.ndarray, klass: np.ndarray, shown: np.ndarray) -> float:
    """L of the protocol (3.6): the Dice of the marks with the class voxels that the
    scan could show; class voxels that it could not show are left out of every count."""
    of_class = klass > 0
    return dice(marks & ~(of_class & ~shown), of_class & shown)


def c4(
    signal: np.ndarray,
    tail_label: np.ndarray,
    klass: np.ndarray,
    shown: np.ndarray,
    bounds: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """C4: the rule "same value in the next sample to within 2 %" finds the voxels
    with more tail than flow at a Dice below 0.5, and added to a threshold it lifts
    the threshold's L by less than 0.05.

    The rule is read in every form of the table (``least_values_v``: the least value
    that a marked voxel must exceed; 0 is the rule as it is worded, in which two exact
    zeros are the same value). A volume passes when every form stays within both
    limits; the numbers at the top are the worst over the forms. The Dice with the
    tail label is taken over the samples that have a sample below. The threshold is
    rule 1 of the protocol: the best of 40 levels, the percentiles 50 to 99.5 of the
    volume; "added" means that a voxel which the rule marks is not called lumen, with
    the level searched again."""
    bounds = limits() if bounds is None else bounds
    rule = bounds["C4"]
    tail_label = np.asarray(tail_label, dtype=bool)
    first, last, count = rule["threshold_percentiles"]
    levels = np.percentile(signal, np.linspace(first, last, int(count)))
    above = [signal > level for level in levels]
    plain = max(lumen_dice(marks, klass, shown) for marks in above)
    forms = []
    for least_value in rule["least_values_v"]:
        same = same_as_next(signal, rule["same_within"], least_value)
        marked = int(same.sum())
        with_rule = max(lumen_dice(marks & ~same, klass, shown) for marks in above)
        forms.append(
            {
                "least_value_v": least_value,
                "voxels_marked_by_the_rule": marked,
                "dice_of_the_rule_on_the_tail_label": dice(same[:-1], tail_label[:-1]),
                "precision_of_the_rule_on_the_tail_label": float(
                    (same[:-1] & tail_label[:-1]).sum() / max(marked, 1)
                ),
                "l_of_the_best_threshold_with_the_rule": with_rule,
                "lift_of_l": with_rule - plain,
            }
        )
    on_tail = max(form["dice_of_the_rule_on_the_tail_label"] for form in forms)
    lift = max(form["lift_of_l"] for form in forms)
    return {
        "check": "C4",
        "dice_of_the_rule_on_the_tail_label": on_tail,
        "limit_dice": rule["most_dice_on_tail"],
        "l_of_the_best_threshold": plain,
        "lift_of_l": lift,
        "limit_lift": rule["most_lift_of_l"],
        "voxels_with_the_tail_label": int(tail_label.sum()),
        "forms": forms,
        "passes": bool(on_tail < rule["most_dice_on_tail"] and lift < rule["most_lift_of_l"]),
    }


# ----------------------------------------------------------------------------
# all four on a scan
# ----------------------------------------------------------------------------
def run(made: Any, klass: np.ndarray, bounds: dict[str, Any] | None = None) -> dict[str, Any]:
    """C1 to C4 on a scan of ``volumes.scan`` (made with the instrument's pictures),
    with the class of every voxel from the truth of its field (``klass`` above 0)."""
    bounds = limits() if bounds is None else bounds
    physics = made.physics
    factor = physics.get("f") or 1.0
    asked = (
        physics.get("noise_family", bounds["C2"]["asked_of_noise_family"])
        == bounds["C2"]["asked_of_noise_family"]
    )
    found = {
        "C1": c1(made.tail, made.tail_free, made.flow, bounds),
        "C2": c2(
            made.noise, made.zone, made.chain["zone_noise"], float(factor), asked, bounds
        ),
        "C3": c3(made.noise, made.zone, made.signal, bounds),
        "C4": c4(made.signal, made.tail_label, klass, made.shown, bounds),
    }
    found["passes"] = {name: found[name]["passes"] for name in ("C1", "C2", "C3", "C4")}
    return found
