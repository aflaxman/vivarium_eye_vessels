"""The seven rules without learning of experiment 3D-1 (protocol, 4.4 and 12.6).

    rules.py search        # every number of every rule, on the six held scans of eye 6006
    rules.py test          # the rules on the test volumes, once; the scores are sealed

Each rule marks lumen only, on the bytes of a volume (what a network sees). Every number
of a rule is set by a search over the grid of the protocol, once for each of four scores:
L and U, each in the row "all" and in the row "capillary" (mean over the six scans).

A rule is a set of variants (a smoothing, a factor, a reach), and in each variant a mark
is "the value is above a level, and a condition holds". The 40 levels are the percentiles
50 to 99.5 of the values of the variant in that volume. The search counts the marks of
all 40 levels of a variant at once, from one table of counts by the place of a voxel in
the truth; ``marks`` makes the marks of one choice directly, and a test holds the two
against each other and against ``scores.py``.

Where the protocol's text leaves a choice (the cut of rule 3, "above" in rule 6, the top
sample in rule 4, the ends in rule 7): see DEPARTURES.md. Beside the rules stand two
floors of addendum 1: the prior by sample (A.13), which reads no volume, and for K the
rule "every voxel is of the commoner kind of eye 6006" (A.15).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Iterator

import numpy as np
from scipy import ndimage

import data
import places
import scores

LEVELS = np.linspace(50.0, 99.5, 40)
RULES = (1, 2, 3, 4, 5, 6, 7)
NUMBERS = ("L.all", "L.capillary", "U.all", "U.capillary")
SCALES_UM = (5.0, 10.0, 15.0, 25.0)
SIDES_UM = (places.SAMPLE_UM, places.PITCH_UM, places.PITCH_UM)
ALPHA = 0.5
CATEGORIES = 11


# ----------------------------------------------------------------------------
# the place of a voxel in the truth, and scores from counts
# ----------------------------------------------------------------------------
def categories(truth: dict[str, np.ndarray], rows: np.ndarray) -> np.ndarray:
    """The category of every voxel: 0 a class voxel that the scan could not show (left
    out of every count); 1 a shown wide class voxel, 2 a shown capillary one; 3, 4, 5 no
    class voxel, where a false mark goes to the wide row, the capillary row, both; and 5
    more for each inside the mask "under another vessel"."""
    klass = truth["klass"]
    category = rows.astype(np.uint8) + 2
    category[klass > 0] = np.where(klass[klass > 0] == 3, 2, 1)
    category[truth["under"]] += 5
    category[(klass > 0) & ~truth["shown"]] = 0
    return category


def four_numbers(counts: np.ndarray, totals: np.ndarray) -> dict[str, np.ndarray]:
    """L and U in the rows "all" and "capillary" from the number of marks in every
    category (last axis) and the number of voxels in every category."""
    n = counts.astype(np.float64)

    def of(hit: np.ndarray, false: np.ndarray, positive: float) -> np.ndarray:
        with np.errstate(divide="ignore", invalid="ignore"):
            return 2 * hit / (2 * hit + false + (positive - hit))

    return {
        "L.all": of(
            n[..., 1] + n[..., 2] + n[..., 6] + n[..., 7],
            n[..., 3] + n[..., 4] + n[..., 5] + n[..., 8] + n[..., 9] + n[..., 10],
            float(totals[1] + totals[2] + totals[6] + totals[7]),
        ),
        "L.capillary": of(
            n[..., 2] + n[..., 7],
            n[..., 4] + n[..., 5] + n[..., 9] + n[..., 10],
            float(totals[2] + totals[7]),
        ),
        "U.all": of(
            n[..., 6] + n[..., 7],
            n[..., 8] + n[..., 9] + n[..., 10],
            float(totals[6] + totals[7]),
        ),
        "U.capillary": of(n[..., 7], n[..., 9] + n[..., 10], float(totals[7])),
    }


def counts_above(
    category: np.ndarray, index: np.ndarray, condition: np.ndarray | None = None
) -> np.ndarray:
    """For each of the 40 levels the number of voxels of every category whose value is
    above the level and for which the condition holds: (40, categories)."""
    code = category.astype(np.int32) * (len(LEVELS) + 1) + index
    if condition is not None:
        code = code[condition]
    table = np.bincount(code.ravel(), minlength=CATEGORIES * (len(LEVELS) + 1))
    table = table.reshape(CATEGORIES, len(LEVELS) + 1)
    return table[:, ::-1].cumsum(axis=1)[:, ::-1][:, 1:].T


# ----------------------------------------------------------------------------
# the rules
# ----------------------------------------------------------------------------
def smoothed(values: np.ndarray, in_plane: float, in_depth: float) -> np.ndarray:
    if in_plane == 0 and in_depth == 0:
        return values
    return ndimage.gaussian_filter(values, (in_depth, in_plane, in_plane), mode="reflect")


def eigenvalues(a: list[np.ndarray]) -> np.ndarray:
    """The eigenvalues of symmetric 3 x 3 matrices given as xx, yy, zz, xy, xz, yz, in the
    order of their size without sign (the smallest first): (3, ...)."""
    xx, yy, zz, xy, xz, yz = (part.astype(np.float64) for part in a)
    off = xy * xy + xz * xz + yz * yz
    mean = (xx + yy + zz) / 3.0
    spread = np.sqrt(
        ((xx - mean) ** 2 + (yy - mean) ** 2 + (zz - mean) ** 2 + 2.0 * off) / 6.0
    )
    safe = np.where(spread > 0, spread, 1.0)
    bxx, byy, bzz = (xx - mean) / safe, (yy - mean) / safe, (zz - mean) / safe
    bxy, bxz, byz = xy / safe, xz / safe, yz / safe
    half_det = 0.5 * (
        bxx * (byy * bzz - byz * byz)
        - bxy * (bxy * bzz - byz * bxz)
        + bxz * (bxy * byz - byy * bxz)
    )
    angle = np.arccos(np.clip(half_det, -1.0, 1.0)) / 3.0
    first = mean + 2.0 * spread * np.cos(angle)
    third = mean + 2.0 * spread * np.cos(angle + 2.0 * np.pi / 3.0)
    found = np.stack([first, 3.0 * mean - first - third, third])
    order = np.argsort(np.abs(found), axis=0)
    return np.take_along_axis(found, order, axis=0).astype(np.float32)


def hessians(values: np.ndarray) -> list[np.ndarray]:
    """For each scale the eigenvalues of the Hessian of the volume, from Gaussian second
    derivatives with the voxel's true sides, each times the square of the scale."""
    found = []
    orders = ((2, 0, 0), (0, 2, 0), (0, 0, 2), (1, 1, 0), (1, 0, 1), (0, 1, 1))
    for scale in SCALES_UM:
        sigma = tuple(scale / side for side in SIDES_UM)
        parts = []
        for order in orders:
            factor = float(np.prod([s**o for s, o in zip(sigma, order)]))
            parts.append(
                ndimage.gaussian_filter(values, sigma, order=order, mode="reflect") * factor
            )
        found.append(eigenvalues(parts))
    return found


def vesselness(of_scales: list[np.ndarray], beta: float, c_share: float) -> np.ndarray:
    """Frangi's measure for bright tubes in 3D, the largest over the scales; c is a share
    of the largest Hessian norm of each scale; alpha is 0.5."""
    out = np.zeros(of_scales[0].shape[1:], dtype=np.float32)
    for l1, l2, l3 in of_scales:
        norm2 = l1 * l1 + l2 * l2 + l3 * l3
        c = c_share * float(np.sqrt(norm2.max())) + 1e-12
        with np.errstate(divide="ignore", invalid="ignore", under="ignore"):
            plate = np.where(l3 != 0, (l2 / l3) ** 2, 0.0)
            blob = np.where((l2 != 0) & (l3 != 0), l1 * l1 / np.abs(l2 * l3), 0.0)
            measure = (
                (1.0 - np.exp(-plate / (2 * ALPHA * ALPHA)))
                * np.exp(-blob / (2 * beta * beta))
                * (1.0 - np.exp(-norm2 / (2 * c * c)))
            )
        measure = np.where((l2 < 0) & (l3 < 0), measure, 0.0)
        out = np.maximum(out, measure.astype(np.float32))
    return out


def largest_above(values: np.ndarray) -> np.ndarray:
    """The largest value above each voxel in its A-scan; 0 for the top sample."""
    above = np.zeros_like(values)
    above[1:] = np.maximum.accumulate(values, axis=0)[:-1]
    return above


def differs_from_below(values: np.ndarray, share: float) -> np.ndarray:
    """The value differs from the value below it by more than ``share`` of the larger of
    the two; the last sample is taken as different."""
    different = np.ones(values.shape, dtype=bool)
    upper, lower = values[:-1], values[1:]
    different[:-1] = np.abs(upper - lower) > share * np.maximum(upper, lower)
    return different


def on_a_ridge(values: np.ndarray) -> np.ndarray:
    """Not below either neighbour in depth, and not below either neighbour along at
    least one of the four directions of the plane. A neighbour outside the volume does
    not count against a voxel."""
    low = np.float32(-np.inf)
    padded = np.pad(values, 1, mode="constant", constant_values=low)
    centre = padded[1:-1, 1:-1, 1:-1]

    def at(dz: int, dy: int, dx: int) -> np.ndarray:
        nz, ny, nx = values.shape
        return padded[1 + dz : 1 + dz + nz, 1 + dy : 1 + dy + ny, 1 + dx : 1 + dx + nx]

    in_depth = (centre >= at(-1, 0, 0)) & (centre >= at(1, 0, 0))
    in_plane = np.zeros(values.shape, dtype=bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        in_plane |= (centre >= at(0, dy, dx)) & (centre >= at(0, -dy, -dx))
    return in_depth & in_plane


def variants(
    rule: int, volume: np.ndarray
) -> Iterator[tuple[dict[str, Any], np.ndarray, np.ndarray | None]]:
    """The variants of a rule on one volume: the numbers of the variant, the values that
    are held against a level, and the condition beside the level (None for none; for rule
    7 the ridge)."""
    values = volume.astype(np.float32)
    if rule == 1:
        yield {}, values, None
    elif rule == 2:
        for in_plane in (0.5, 1.0, 1.5):
            for in_depth in (0.0, 0.5, 1.0):
                yield (
                    {"sigma_plane": in_plane, "sigma_depth": in_depth},
                    smoothed(values, in_plane, in_depth),
                    None,
                )
    elif rule == 3:
        of_scales = hessians(values)
        for beta in (0.5, 1.0):
            for c_share in (0.25, 0.5):
                yield {"beta": beta, "c": c_share}, vesselness(of_scales, beta, c_share), None
    elif rule == 4:
        above = largest_above(values)
        for q in np.round(np.arange(3, 13) * 0.1, 1).tolist():
            yield {"q": q}, values, values > np.float32(q) * above
    elif rule == 5:
        for share in (0.02, 0.05, 0.1, 0.2):
            yield {"r": share}, values, differs_from_below(values, share)
    elif rule == 6:
        for reach in (1, 2, 3):
            local = ndimage.maximum_filter(values, size=(1, 2 * reach + 1, 2 * reach + 1))
            for q in np.round(np.arange(5, 11) * 0.1, 1).tolist():
                yield {"q": q, "r": reach}, values, values >= np.float32(q) * local
    elif rule == 7:
        for in_plane in (0.0, 0.5, 1.0):
            for in_depth in (0.0, 0.5):
                smooth = smoothed(values, in_plane, in_depth)
                yield (
                    {"sigma_plane": in_plane, "sigma_depth": in_depth},
                    smooth,
                    on_a_ridge(smooth),
                )
    else:
        raise ValueError(f"The rules are {RULES}; got {rule!r}.")


def high_levels(low: int) -> list[int | None]:
    """The high levels of rule 7 for a low level: none, or every third level above it."""
    return [None] + list(range(low + 3, len(LEVELS), 3))


def candidates(
    rule: int, volume: np.ndarray, category: np.ndarray
) -> tuple[list[dict[str, Any]], np.ndarray]:
    """Every choice of the numbers of a rule with the counts of its marks on one volume
    by category: (choices, categories)."""
    chosen: list[dict[str, Any]] = []
    counts: list[np.ndarray] = []
    for numbers, values, condition in variants(rule, volume):
        index = np.searchsorted(np.percentile(values, LEVELS), values, side="left")
        if rule == 7:
            everything = counts_above(category, index)
            ridge = counts_above(category, index, condition)
            for low in range(len(LEVELS)):
                for high in high_levels(low):
                    chosen.append({**numbers, "low": low, "high": high})
                    extra = 0 if high is None else everything[high] - ridge[high]
                    counts.append(ridge[low] + extra)
        else:
            table = counts_above(category, index, condition)
            for level in range(len(LEVELS)):
                chosen.append({**numbers, "level": level})
                counts.append(table[level])
    return chosen, np.array(counts)


def marks(rule: int, numbers: dict[str, Any], volume: np.ndarray) -> np.ndarray:
    """The marks of a rule with its numbers on one volume."""
    names = ("level", "low", "high")
    fixed = {name: value for name, value in numbers.items() if name not in names}
    for of_variant, values, condition in variants(rule, volume):
        if of_variant != fixed:
            continue
        levels = np.percentile(values, LEVELS)
        if rule == 7:
            kept = (values > levels[numbers["low"]]) & condition
            if numbers["high"] is not None:
                kept |= values > levels[numbers["high"]]
            return kept
        kept = values > levels[numbers["level"]]
        return kept if condition is None else kept & condition
    raise ValueError(f"Rule {rule} has no variant with the numbers {fixed}.")


def answer_values(rule: int, numbers: dict[str, Any], volume: np.ndarray) -> np.ndarray:
    """The values that the level of a rule 1 to 3 cuts: its answer without a threshold."""
    fixed = {name: value for name, value in numbers.items() if name != "level"}
    for of_variant, values, _ in variants(rule, volume):
        if of_variant == fixed:
            return values
    raise ValueError(f"Rule {rule} has no variant with the numbers {fixed}.")


# ----------------------------------------------------------------------------
# the search and the test
# ----------------------------------------------------------------------------
def search(
    field: int, family: str, scans: tuple[int, ...], rules: tuple[int, ...] = RULES
) -> dict:
    """The best numbers of every rule for each of the four scores, on the scans of one
    field: the mean over the scans; of equal means the choice that comes first."""
    truth = data.truth(field, "threshold")
    category = categories(truth, scores.false_rows(truth["klass"]))
    totals = np.bincount(category.ravel(), minlength=CATEGORIES)
    found: dict[str, Any] = {}
    for rule in rules:
        began = time.time()
        summed: dict[str, np.ndarray] = {}
        chosen: list[dict[str, Any]] = []
        for q in scans:
            volume = data.volume(field, family, q, "threshold")["volume"]
            chosen, counts = candidates(rule, volume, category)
            for name, values in four_numbers(counts, totals).items():
                summed[name] = summed.get(name, 0.0) + np.nan_to_num(values) / len(scans)
        found[f"rule{rule}"] = {
            name: {
                "numbers": chosen[int(np.argmax(summed[name]))],
                "mean_score_in_the_search": float(summed[name].max()),
            }
            for name in NUMBERS
        }
        found[f"rule{rule}"]["choices_searched"] = len(chosen)
        found[f"rule{rule}"]["seconds"] = round(time.time() - began, 1)
    return found


def best_rule(found: dict[str, Any]) -> dict[str, str]:
    """For each of the four scores the rule with the highest score in the search."""
    return {
        name: max(
            (rule for rule in found if rule.startswith("rule")),
            key=lambda rule: found[rule][name]["mean_score_in_the_search"],
        )
        for name in NUMBERS
    }


def commoner_kind(truth: dict[str, np.ndarray]) -> dict[str, int]:
    """The reference of K (addendum 1, A.15): the kind (1 artery, 2 vein) that is commoner
    among the K voxels of a field, for K3, and among its K2 pixels, for K2; an artery at
    equal numbers."""
    k = truth["k"]
    pixels = scores.one_kind(scores.k2_of(k))
    return {
        "K3": 1 if (k == 1).sum() >= (k == 2).sum() else 2,
        "K2": 1 if (pixels == 1).sum() >= (pixels == 2).sum() else 2,
    }


def sample_shares(
    truth: dict[str, np.ndarray], inside: np.ndarray | None = None
) -> np.ndarray:
    """The prior by sample (addendum 1, A.13): for each sample its class voxels outside I
    over its voxels outside I; with ``inside`` every count is taken inside the mask of
    3.4. 0 for a sample without a voxel to count."""
    of_class = truth["klass"] > 0
    counted = ~(of_class & ~truth["shown"])
    if inside is not None:
        counted = counted & inside
    voxels = counted.sum(axis=(1, 2))
    positives = (of_class & counted).sum(axis=(1, 2))
    return np.where(voxels > 0, positives / np.maximum(voxels, 1), 0.0)


def prior_marks(samples: list[int], shape: tuple[int, ...]) -> np.ndarray:
    """Every voxel of the samples named is marked: a rule that reads no volume."""
    marks = np.zeros(shape, dtype=bool)
    marks[list(samples)] = True
    return marks


def prior_by_sample(truth: dict[str, np.ndarray], rows: np.ndarray) -> dict[str, Any]:
    """For L and for U the level of the share by sample with the best score on the
    field (of equal scores the lowest level), and the samples at or above it."""
    found = {}
    for name, inside in (("L.all", None), ("U.all", truth["under"])):
        shares = sample_shares(truth, inside)
        best: tuple[float, float, list[int]] = (-1.0, 0.0, [])
        for level in sorted(set(shares.tolist())):
            samples = np.flatnonzero(shares >= level).tolist()
            marks = prior_marks(samples, truth["klass"].shape)
            value = scores.lumen_rows(marks, truth, rows, inside)["all"]["dice"]
            if not np.isnan(value) and value > best[0]:
                best = (float(value), float(level), samples)
        found[name] = {
            "shares_by_sample": [round(float(v), 6) for v in shares],
            "level": best[1],
            "samples_marked": best[2],
            "score_in_the_search": best[0],
        }
    return found


def run_search(scans: tuple[int, ...] | None = None, rules: tuple[int, ...] = RULES) -> Path:
    out = places.runs_root() / "rules"
    out.mkdir(parents=True, exist_ok=True)
    found = search(places.EYE_THRESHOLD, places.TEST_FAMILY, scans or places.SCANS, rules)
    truth = data.truth(places.EYE_THRESHOLD, "threshold")
    record = {
        "field": places.EYE_THRESHOLD,
        "family": places.TEST_FAMILY,
        "scans": list(scans or places.SCANS),
        "rules": found,
        "best_rule": best_rule(found),
        "commoner_kind_of_k": commoner_kind(truth),
        "prior_by_sample": prior_by_sample(truth, scores.false_rows(truth["klass"])),
        "written": places.utc(),
        "protocol_sha256": places.PROTOCOL_SHA256,
    }
    (out / "rules.json").write_text(json.dumps(record, indent=1))
    return out / "rules.json"


def run_test(
    fields: tuple[int, ...] | None = None, scans: tuple[int, ...] | None = None
) -> Path:
    """The rules on the main test volumes: answers as packed bits and the sealed scores."""
    import evaluate

    out = places.runs_root() / "rules"
    record = json.loads((out / "rules.json").read_text())
    helper = evaluate.depth_over_width_function()
    kinds = record["commoner_kind_of_k"]
    prior = record["prior_by_sample"]
    sealed: dict[str, Any] = {}
    reference: list[dict[str, float]] = []
    for field in fields or places.EYES_TEST:
        truth = data.truth(field, "score")
        rows, runs = scores.false_rows(truth["klass"]), scores.runs_of(truth["k"])
        shape = truth["k"].shape
        of_one_kind = {
            "artery": np.full(shape, kinds["K3"] == 1),
            "artery_2d": np.full(shape[1:], kinds["K2"] == 1),
        }
        reference.append(scores.score_volume(of_one_kind, truth, None, rows, runs))
        for number, key in (("L.all", "lumen_l"), ("U.all", "lumen_u")):
            by_prior = {key: prior_marks(prior[number]["samples_marked"], shape)}
            sealed.setdefault(f"prior_{number}", {})[f"field{field}"] = scores.score_volume(
                by_prior, truth, None, rows, runs
            )
        for q in scans or places.SCANS:
            scan = data.volume(field, places.TEST_FAMILY, q, "score")
            name = f"{places.TEST_FAMILY}_field{field}_q{q}"
            for rule in [key for key in record["rules"] if key.startswith("rule")]:
                number_of_rule = int(rule[4:])
                for number in NUMBERS:
                    numbers = record["rules"][rule][number]["numbers"]
                    made = marks(number_of_rule, numbers, scan["volume"])
                    key = "lumen_l" if number.startswith("L") else "lumen_u"
                    where = out / f"{rule}_{number}" / "test_answers" / f"{name}.npz"
                    data.save_answers(where, {key: made})
                    found = scores.score_volume({key: made}, truth, scan["tail"], rows, runs)
                    if number == "L.all" and number_of_rule in (1, 2, 3):
                        found["area_under_precision_recall.once"] = (
                            scores.area_under_precision_recall(
                                answer_values(number_of_rule, numbers, scan["volume"]), truth
                            )
                        )
                    if number == "L.all" and number_of_rule in (1, 4):
                        found.update(evaluate.r2_numbers(made, truth, helper))
                    sealed.setdefault(f"{rule}_{number}", {})[name] = found
    record["test"] = {
        "sealed_until_the_queue_has_ended": True,
        "written": places.utc(),
        "main": {key: scores.mean_of(list(per.values())) for key, per in sealed.items()},
        "per_volume": sealed,
        "every_voxel_of_the_commoner_kind": scores.mean_of(reference),
    }
    (out / "rules.json").write_text(json.dumps(record, indent=1))
    return out / "rules.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("what", choices=("search", "test"))
    parser.add_argument("--scans", default=None)
    parser.add_argument("--fields", default=None)
    parser.add_argument("--rules", default=None)
    args = parser.parse_args()

    def numbers(text: str | None) -> tuple[int, ...] | None:
        return tuple(int(item) for item in text.split(",")) if text else None

    if args.what == "search":
        places.guard("train")
        path = run_search(numbers(args.scans), numbers(args.rules) or RULES)
        print(f"the numbers of the rules are in {path}")
    else:
        places.guard("score")
        path = run_test(numbers(args.fields), numbers(args.scans))
        print(f"the rules were run on the test volumes; their scores are sealed in {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
