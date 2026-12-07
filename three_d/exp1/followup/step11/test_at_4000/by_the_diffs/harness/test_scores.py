"""Tests of the two scorers: the planted volumes of the self-test, random fields scored
twice, and the rules of the protocol's 3.4 to 3.6 written a third time as plain loops."""

from __future__ import annotations

import itertools
import math

import numpy as np
import pytest

import scores
import scores_second
import selftest

SHAPE = (8, 12, 12)


def random_field(seed: int, shape: tuple[int, int, int] = SHAPE) -> dict[str, np.ndarray]:
    """A small field of random boxes of the three kinds, with its masks by plain rules."""
    rng = np.random.default_rng([seed, 7])
    klass = np.zeros(shape, dtype=np.uint8)
    calibre = np.zeros(shape, dtype=np.float32)
    for _ in range(14):
        kind = int(rng.integers(1, 4))
        um = float(rng.choice([6.0, 12.0] if kind == 3 else [12.0, 20.0, 30.0]))
        z, y, x = (int(rng.integers(0, n)) for n in shape)
        dz, dy, dx = (int(rng.integers(1, 4)) for _ in shape)
        klass[z : z + dz, y : y + dy, x : x + dx] = kind
        calibre[z : z + dz, y : y + dy, x : x + dx] = um
    shown = rng.random(shape) < 0.9
    both = (rng.random(shape) < 0.05) & (klass > 0) & (klass < 3)
    truth = {"klass": klass, "calibre_um": calibre, "shown": shown, "both": both}
    truth["tail"] = rng.random(shape) < 0.4
    truth["under"] = under_by_its_words(klass, calibre)
    k = np.where((klass < 3) & (calibre >= 15.0) & shown & ~both, klass, 0).astype(np.uint8)
    large = ((klass > 0) & (klass < 3) & (calibre >= 15.0) & shown).any(axis=0)
    truth.update(
        k=k,
        k2=((k == 1).any(axis=0) + 2 * (k == 2).any(axis=0)).astype(np.uint8),
        label_lumen=((klass > 0) & shown).any(axis=0),
        label_large=large,
        label_capillary=((klass == 3) & shown).any(axis=0) & ~large,
    )
    return truth


def under_by_its_words(klass: np.ndarray, calibre: np.ndarray) -> np.ndarray:
    """Protocol, 3.4, voxel by voxel: a thick voxel lies above and is not of the voxel's
    own run (the voxel is not thick, or of another kind, or a voxel that is not thick
    lies between the two)."""
    thick = (klass > 0) & (calibre >= 10.0)
    under = np.zeros(klass.shape, dtype=bool)
    samples, rows, columns = klass.shape
    for row, column in itertools.product(range(rows), range(columns)):
        for s in range(samples):
            for above in range(s):
                if not thick[above, row, column]:
                    continue
                own_run = (
                    thick[s, row, column]
                    and klass[above, row, column] == klass[s, row, column]
                    and thick[above : s + 1, row, column].all()
                    and (klass[above : s + 1, row, column] == klass[s, row, column]).all()
                )
                if not own_run:
                    under[s, row, column] = True
    return under


def widest_by_its_words(klass: np.ndarray, calibre: np.ndarray) -> np.ndarray:
    """Addendum 1, A.13, voxel by voxel: the calibre of the widest thick voxel above that
    is not of the voxel's own run."""
    thick = (klass > 0) & (calibre >= 10.0)
    widest = np.zeros(klass.shape, dtype=np.float32)
    samples, rows, columns = klass.shape
    for row, column in itertools.product(range(rows), range(columns)):
        for s in range(samples):
            for above in range(s):
                if not thick[above, row, column]:
                    continue
                own_run = (
                    thick[above : s + 1, row, column].all()
                    and (klass[above : s + 1, row, column] == klass[s, row, column]).all()
                )
                if not own_run:
                    widest[s, row, column] = max(
                        widest[s, row, column], calibre[above, row, column]
                    )
    return widest


def rows_by_their_words(klass: np.ndarray) -> np.ndarray:
    """Protocol, 3.6, voxel by voxel, with squared distances as whole numbers."""
    wide = np.argwhere((klass == 1) | (klass == 2))
    capillary = np.argwhere(klass == 3)
    rows = np.zeros(klass.shape, dtype=np.uint8)
    for place in np.argwhere(klass == 0):
        to_wide = ((wide - place) ** 2).sum(axis=1).min() if len(wide) else 10**6
        to_capillary = (
            ((capillary - place) ** 2).sum(axis=1).min() if len(capillary) else 10**6
        )
        among_26 = len(wide) and (np.abs(wide - place).max(axis=1) <= 1).any()
        if among_26:
            row = 1
        elif min(to_wide, to_capillary) <= 4:
            row = 1 if to_wide < to_capillary else 2 if to_capillary < to_wide else 3
        else:
            row = 3
        rows[tuple(place)] = row
    return rows


def random_answer(seed: int, truth: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    rng = np.random.default_rng([seed, 11])
    shape = truth["klass"].shape
    marks = ((truth["klass"] > 0) & (rng.random(shape) < 0.7)) | (rng.random(shape) < 0.05)
    return {
        "lumen_l": marks,
        "lumen_u": marks ^ (rng.random(shape) < 0.02),
        "artery": rng.random(shape) < 0.5,
        "artery_2d": rng.random(shape[1:]) < 0.5,
        "p_lumen": rng.random(shape[1:]) < 0.6,
        "p_large": rng.random(shape[1:]) < 0.3,
        "p_capillary": rng.random(shape[1:]) < 0.3,
    }


def same(a: float, b: float) -> bool:
    return (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-9


def test_the_planted_volumes() -> None:
    assert selftest.run(verbose=False) == []


def test_the_self_test_can_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    planted = selftest.cases()
    planted[1]["expected"]["L.capillary"] += 0.001
    planted[2]["answer"]["lumen_l"] = planted[0]["answer"]["lumen_l"]
    monkeypatch.setattr(selftest, "cases", lambda: planted)
    failures = selftest.run(verbose=False)
    assert any("L.capillary" in failure and "shifted" in failure for failure in failures)
    assert any("empty" in failure and "L.all" in failure for failure in failures)


@pytest.mark.parametrize("seed", range(6))
def test_two_scorers_agree_on_a_random_field(seed: int) -> None:
    truth = random_field(seed)
    answer = random_answer(seed, truth)
    first = scores.score_volume(answer, truth, truth["tail"])
    derived = scores_second.derive(
        truth["klass"], truth["calibre_um"], truth["both"], truth["shown"]
    )
    assert np.array_equal(
        derived["widest"], widest_by_its_words(truth["klass"], truth["calibre_um"])
    )
    assert np.array_equal(
        scores.widest_above(truth["klass"], truth["calibre_um"]), derived["widest"]
    )
    assert np.array_equal(derived["widest"] > 0, truth["under"])
    for name in ("under", "k", "label_lumen", "label_large", "label_capillary"):
        assert np.array_equal(derived[name], truth[name]), name
    second = scores_second.score(answer, derived, truth["tail"])
    compared = 0
    for name in scores.READ_BY_A_TEST + scores.BESIDE_E:
        assert (name in first) == (name in second), name
        if name in first:
            assert same(float(first[name]), float(second[name])), (
                name,
                first[name],
                second[name],
            )
            compared += 1
    assert compared == len(scores.READ_BY_A_TEST) + len(scores.BESIDE_E)


@pytest.mark.parametrize("seed", range(4))
def test_the_rows_of_false_marks_by_their_words(seed: int) -> None:
    klass = random_field(seed)["klass"]
    by_words = rows_by_their_words(klass)
    free = klass == 0
    assert np.array_equal(scores.false_rows(klass)[free], by_words[free])
    assert np.array_equal(scores_second.rows_of_false_marks(klass)[free], by_words[free])
    assert set(np.unique(by_words[free])) <= {1, 2, 3}


def test_the_rows_without_any_wide_or_any_capillary_voxel() -> None:
    klass = np.zeros(SHAPE, dtype=np.uint8)
    klass[3, 5, 5] = 3
    for rows in (scores.false_rows(klass), scores_second.rows_of_false_marks(klass)):
        assert rows[3, 5, 7] == 2 and rows[3, 5, 8] == 3 and rows[4, 6, 6] == 2
    klass[3, 5, 5] = 1
    for rows in (scores.false_rows(klass), scores_second.rows_of_false_marks(klass)):
        assert rows[3, 5, 7] == 1 and rows[3, 5, 8] == 3 and rows[4, 6, 6] == 1


@pytest.mark.parametrize("seed", range(4))
def test_under_another_vessel_by_its_words(seed: int) -> None:
    truth = random_field(seed)
    assert np.array_equal(
        scores_second.under_another(truth["klass"], truth["calibre_um"]), truth["under"]
    )


def test_runs_touch_by_26_neighbours_and_the_first_of_two_equal_runs_is_left_out() -> None:
    k = np.zeros(SHAPE, dtype=np.uint8)
    k[1, 1, 1] = k[2, 2, 2] = 1  # touch at a corner: one run of two
    k[5, 5, 5] = k[5, 5, 6] = 1  # a second run of two, later in the array
    k[1, 8, 8] = 1  # alone: two voxels from nothing
    runs = scores.runs_of(k)
    assert sorted(runs[1][1].tolist()) == [1, 2, 2]
    fewer = scores.without_largest(k, runs)
    assert fewer[1, 1, 1] == 0 and fewer[2, 2, 2] == 0 and fewer[5, 5, 5] == 1
    first, places_of = scores_second.joined_runs(k, 1)
    starts, sizes = np.unique(first, return_counts=True)
    assert sorted(sizes.tolist()) == [1, 2, 2]
    largest = starts[int(np.argmax(sizes))]
    assert set(places_of[first == largest].tolist()) == {
        int(np.ravel_multi_index((1, 1, 1), SHAPE)),
        int(np.ravel_multi_index((2, 2, 2), SHAPE)),
    }


def test_marks_in_voxels_that_the_scan_could_not_show_change_nothing() -> None:
    truth = selftest.planted()
    of_class = truth["klass"] > 0
    hidden = of_class & ~truth["shown"]
    assert hidden.sum() == 4
    with_them = scores.lumen_rows(of_class, truth)
    without = scores.lumen_rows(of_class & ~hidden, truth)
    assert with_them == without
    only_them = scores.lumen_rows(hidden, truth)
    assert only_them["all"]["dice"] == 0.0 and only_them["all"]["false"] == 0


def test_the_area_under_precision_against_recall() -> None:
    truth = {
        "klass": np.array([[[3, 0, 3, 0, 3]]], dtype=np.uint8),
        "shown": np.array([[[1, 1, 1, 1, 0]]], dtype=bool),
    }
    answer = np.array([[[0.9, 0.8, 0.7, 0.6, 1.0]]])
    # the fifth voxel is left out; precision at the two voxels of P: 1/1 and 2/3
    assert scores.area_under_precision_recall(answer, truth) == pytest.approx(
        (1.0 + 2.0 / 3.0) / 2.0
    )


def test_a_mean_over_volumes_leaves_out_what_says_nothing() -> None:
    found = scores.mean_of([{"a": 1.0, "b": float("nan")}, {"a": 0.0, "b": 0.5}, {"a": 0.5}])
    assert found["a"] == pytest.approx(0.5) and found["b"] == pytest.approx(0.5)
    assert math.isnan(scores.mean_of([{"c": float("nan")}])["c"])


def test_a_forced_choice_needs_no_lumen_mark() -> None:
    truth = selftest.planted()
    answer = {"artery": truth["klass"] == 1, "artery_2d": truth["k2"] == 1}
    found = scores.score_volume(answer, truth)
    assert found["K3"] == 1.0 and found["K2"] == 1.0 and "L.all" not in found
    assert found["on_top.pixels"] == 4 and found["on_top.right"] == 1.0


def test_the_old_share_stands_beside_the_rate_e_for_the_l_and_for_the_u_marks() -> None:
    # addendum 1, A.9: printed for the marks of the score in which S3 passed; the planted
    # answer that is shifted by one sample, with the counts of the self-test's text
    case = selftest.cases()[1]
    truth = case["truth"]
    found = scores.score_volume(case["answer"], truth, truth["tail"])
    # 889 marks, 224 of them in voxels with tail and no class voxel
    assert found["marks_in_tail_without_class"] == pytest.approx(224 / 889)
    # inside the mask of 3.4: 464 marks, the same 224 in the tail
    assert found["marks_in_tail_without_class.U"] == pytest.approx(224 / 464)
    # these counts are those of the rate as addendum 1 worded it, which is printed beside
    # the rate of addendum 2 (6.3) under a name of its own
    old = "e_as_addendum_1"
    assert found[f"{old}.L.tail_part"] == pytest.approx(224 / 2356)
    assert found[f"{old}.L.empty_part"] == pytest.approx(245 / 22355)
    assert found[f"{old}.U.tail_part"] == pytest.approx(224 / 2356)
    assert found[f"{old}.U.empty_part"] == pytest.approx(220 / 2540)
    for name in ("L", "U"):
        assert found[f"{old}.{name}"] == pytest.approx(
            found[f"{old}.{name}.tail_part"] - found[f"{old}.{name}.empty_part"]
        )
        # no sample of the planted field holds 500 voxels with a tail: e says nothing
        assert math.isnan(found[f"e.{name}"]) and found[f"e.{name}.samples"] == 0
    # a rule or a 2D answer without lumen marks has neither
    flat = {name: marks for name, marks in case["answer"].items() if name.startswith("p_")}
    assert not any(
        name.startswith(("e.", "marks_in_tail"))
        for name in scores.score_volume(flat, truth, truth["tail"])
    )
