"""Planted cases for the two scorers of experiment 3D-1, written from the words of the
protocol (3.2 to 3.6, 12.4) and of addendum 1 (A.9, A.13) by a reader who built neither.

    planted_by_the_reader.py planted     # one made-up field, four answers
    planted_by_the_reader.py real        # three simulated scans of cache_few, both scorers

The made-up field is 16 x 30 x 30 voxels. Every mask and every score is made a third time
here by plain loops, and a number that can be counted by hand stands as a fraction. No
array of an eye is read in the part ``planted``; the part ``real`` reads the simulated
scans of eyes 6001 and 6006 in ``harness/cache_few`` (prototype networks, flow not solved)
and no test eye.
"""

from __future__ import annotations

import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np

HARNESS = Path(__file__).resolve().parents[2] / "harness"
sys.path.insert(0, str(HARNESS))

import scores  # noqa: E402
import scores_second  # noqa: E402

SHAPE = (16, 30, 30)
BANDS = (("10_15", 10.0, 15.0), ("15_25", 15.0, 25.0), ("25_up", 25.0, math.inf))


def field() -> dict[str, np.ndarray]:
    """The made-up field: class, calibre, the voxels of both kinds, what a scan could
    show, and a tail label."""
    klass = np.zeros(SHAPE, dtype=np.uint8)
    calibre = np.zeros(SHAPE, dtype=np.float32)
    shown = np.ones(SHAPE, dtype=bool)
    both = np.zeros(SHAPE, dtype=bool)

    def put(samples: slice, rows: slice, columns: slice, kind: int, um: float) -> None:
        klass[samples, rows, columns] = kind
        calibre[samples, rows, columns] = um

    put(slice(2, 4), slice(2, 12), slice(2, 12), 1, 30.0)  # artery A1, 200 voxels
    put(slice(2, 4), slice(2, 12), slice(16, 26), 2, 20.0)  # vein V1
    klass[2, 2, 16], calibre[2, 2, 16] = 0, 0.0  # ... less one voxel: 199
    both[3, 11, 25] = True  # ... and one voxel of both kinds: 198 voxels of K
    put(slice(8, 10), slice(16, 26), slice(2, 12), 2, 25.0)  # vein V2, 200 voxels
    put(slice(8, 10), slice(16, 26), slice(16, 26), 1, 15.0)  # artery A2, 200 voxels
    put(slice(4, 5), slice(2, 4), slice(2, 12), 2, 15.0)  # a vein right under A1
    put(slice(6, 7), slice(5, 7), slice(2, 12), 3, 6.0)  # capillaries under A1
    put(slice(11, 12), slice(16, 18), slice(2, 12), 3, 6.0)  # capillaries under V2
    put(slice(11, 12), slice(16, 18), slice(16, 26), 3, 6.0)  # capillaries under A2
    put(slice(13, 14), slice(28, 29), slice(2, 12), 3, 10.0)  # a capillary of 10 um
    put(slice(15, 16), slice(28, 29), slice(2, 12), 3, 9.99)  # capillaries under it
    put(slice(12, 14), slice(2, 4), slice(16, 26), 1, 40.0)  # artery W under V1
    shown[13, 2:4, 16:26] = False  # ... whose lower sample no scan shows
    put(slice(0, 1), slice(28, 29), slice(28, 29), 3, 6.0)  # a capillary alone
    shown[0, 28, 28] = False  # ... that no scan shows
    put(slice(0, 1), slice(16, 17), slice(4, 5), 3, 6.0)  # c1
    put(slice(0, 1), slice(16, 17), slice(6, 7), 1, 8.0)  # w1, a thin artery
    put(slice(0, 1), slice(22, 23), slice(4, 5), 3, 6.0)  # c2
    put(slice(0, 1), slice(22, 23), slice(8, 9), 2, 8.0)  # w2, a thin vein
    tail = np.zeros(SHAPE, dtype=bool)
    tail[5:8, 2:12, 2:12] = True
    return {"klass": klass, "calibre_um": calibre, "shown": shown, "both": both, "tail": tail}


# ----------------------------------------------------------------------------
# the third making: plain loops from the protocol's words
# ----------------------------------------------------------------------------
def by_loops(given: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    klass, calibre, shown = given["klass"], given["calibre_um"], given["shown"]
    samples, rows, columns = klass.shape
    under = np.zeros(klass.shape, dtype=bool)
    widest = np.zeros(klass.shape, dtype=np.float32)
    for r in range(rows):
        for c in range(columns):

            def thick(s: int) -> bool:
                return bool(klass[s, r, c] > 0 and calibre[s, r, c] >= 10.0)

            for s in range(samples):
                start = s
                if thick(s):
                    while (
                        start > 0
                        and thick(start - 1)
                        and klass[start - 1, r, c] == klass[s, r, c]
                    ):
                        start -= 1
                above = [float(calibre[t, r, c]) for t in range(start) if thick(t)]
                under[s, r, c] = bool(above)
                widest[s, r, c] = max(above) if above else 0.0
    of_class = klass > 0
    wide = (klass == 1) | (klass == 2)
    k = np.where(wide & ~given["both"] & (calibre >= 15.0) & shown, klass, 0).astype(np.uint8)
    large = (wide & (calibre >= 15.0) & shown).any(axis=0)
    made = {
        "under": under,
        "widest": widest,
        "k": k,
        "label_lumen": (of_class & shown).any(axis=0),
        "label_large": large,
        "label_capillary": ((klass == 3) & shown).any(axis=0) & ~large,
    }
    # the row of a false mark
    places = np.argwhere(~of_class)
    code = np.full(klass.shape, 0, dtype=np.uint8)
    at_wide, at_capillary = np.argwhere(wide), np.argwhere(klass == 3)
    for z, y, x in places.tolist():
        here = np.array([z, y, x])
        to_wide = np.abs(at_wide - here)
        to_capillary = np.abs(at_capillary - here)
        d_wide = (
            math.sqrt(float((to_wide**2).sum(axis=1).min())) if len(at_wide) else math.inf
        )
        d_capillary = (
            math.sqrt(float((to_capillary**2).sum(axis=1).min()))
            if len(at_capillary)
            else math.inf
        )
        among_26 = bool(len(at_wide)) and bool((to_wide.max(axis=1) <= 1).any())
        if among_26:
            code[z, y, x] = 1
        elif min(d_wide, d_capillary) <= 2.0:
            code[z, y, x] = 3 if d_wide == d_capillary else (1 if d_wide < d_capillary else 2)
        else:
            code[z, y, x] = 3
    made["rows"] = code
    # the runs of K, by 26 neighbours
    runs = np.zeros(klass.shape, dtype=np.int32)
    sizes: dict[int, tuple[int, int]] = {}
    number = 0
    for z, y, x in np.argwhere(k > 0).tolist():
        if runs[z, y, x]:
            continue
        number += 1
        kind, count = int(k[z, y, x]), 0
        queue = deque([(z, y, x)])
        runs[z, y, x] = number
        while queue:
            a, b, c = queue.popleft()
            count += 1
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        p, q, t = a + da, b + db, c + dc
                        if (
                            0 <= p < samples
                            and 0 <= q < rows
                            and 0 <= t < columns
                            and not runs[p, q, t]
                            and k[p, q, t] == kind
                        ):
                            runs[p, q, t] = number
                            queue.append((p, q, t))
        sizes[number] = (kind, count)
    made["runs"], made["run_sizes"] = runs, sizes  # type: ignore[assignment]
    return made


def over(a: float, b: float) -> float:
    return float(a) / float(b) if b else math.nan


def mean_two(a: float, b: float) -> float:
    values = [v for v in (a, b) if not math.isnan(v)]
    return sum(values) / len(values) if values else math.nan


def forced(called: np.ndarray, artery: np.ndarray, vein: np.ndarray) -> float:
    asked = artery | vein
    said_a, said_v = called & asked, ~called & asked
    return mean_two(
        over(2 * int((said_a & artery).sum()), int(said_a.sum()) + int(artery.sum())),
        over(2 * int((said_v & vein).sum()), int(said_v.sum()) + int(vein.sum())),
    )


def scores_by_loops(
    answer: dict[str, np.ndarray], given: dict[str, np.ndarray], made: dict[str, np.ndarray]
) -> dict[str, float]:
    klass, shown, tail = given["klass"], given["shown"], given["tail"]
    of_class = klass > 0
    never, positive = of_class & ~shown, of_class & shown
    code = made["rows"]
    found: dict[str, float] = {}

    def dice_rows(marks: np.ndarray, region: np.ndarray | None, name: str) -> None:
        a, p = marks & ~never, positive
        if region is not None:
            a, p = a & region, p & region
        for row, members, codes in (
            ("all", of_class, (1, 2, 3)),
            ("wide", klass < 3, (1, 3)),
            ("capillary", klass == 3, (2, 3)),
        ):
            mine = p & members & of_class
            h = int((a & mine).sum())
            m = int(mine.sum()) - h
            f = int((a & ~of_class & np.isin(code, codes)).sum())
            found[f"{name}.{row}"] = over(2 * h, 2 * h + f + m)
            found[f"{name}.{row}.recall"] = over(h, h + m)

    for name, key, region in (("L", "lumen_l", None), ("U", "lumen_u", made["under"])):
        dice_rows(answer[key], region, name)
        free = ~of_class if region is None else ~of_class & region
        found[f"e.{name}"] = over(
            int((answer[key] & free & tail).sum()), int((free & tail).sum())
        ) - over(int((answer[key] & free & ~tail).sum()), int((free & ~tail).sum()))
    for band, low, high in BANDS:
        region = (made["widest"] >= low) & (made["widest"] < high)
        a, p = answer["lumen_u"] & ~never & region, positive & region
        h = int((a & p).sum())
        f = int((a & ~of_class).sum())
        found[f"U.{band}"] = over(2 * h, 2 * h + f + int(p.sum()) - h)
        found[f"U.{band}.positives"] = int(p.sum())
    k, runs, sizes = made["k"], made["runs"], made["run_sizes"]
    artery, vein = k == 1, k == 2
    largest = {}
    for kind in (1, 2):
        of_kind = [(n, size) for n, (kd, size) in sizes.items() if kd == kind]  # type: ignore[attr-defined]
        best = max(size for _, size in of_kind)
        largest[kind] = next(n for n, size in of_kind if size == best)
        name = "artery" if kind == 1 else "vein"
        found[f"runs.{name}"] = sum(size >= 200 for _, size in of_kind)
        found[f"largest_run_share.{name}"] = over(best, sum(size for _, size in of_kind))
    fewer_a, fewer_v = artery & (runs != largest[1]), vein & (runs != largest[2])
    found["K3"] = forced(answer["artery"], artery, vein)
    found["K3.without_largest"] = forced(answer["artery"], fewer_a, fewer_v)

    def pixels(a: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        has_a, has_v = a.any(axis=0), v.any(axis=0)
        return has_a & ~has_v, has_v & ~has_a

    found["K2"] = forced(answer["artery_2d"], *pixels(artery, vein))
    found["K2.without_largest"] = forced(answer["artery_2d"], *pixels(fewer_a, fewer_v))
    shares = []
    for kind in (1, 2):
        right = []
        for n, (kd, size) in sizes.items():  # type: ignore[attr-defined]
            if kd != kind or size < 200:
                continue
            votes = int(answer["artery"][runs == n].sum())
            called_artery = 2 * votes >= size
            right.append(called_artery if kind == 1 else not called_artery)
        if right:
            shares.append(sum(right) / len(right))
    found["Kv"] = sum(shares) / len(shares) if shares else math.nan
    for name in ("lumen", "large", "capillary"):
        marks, label = answer[f"p_{name}"], made[f"label_{name}"]
        found[f"P.{name}"] = over(
            2 * int((marks & label).sum()), int(marks.sum()) + int(label.sum())
        )
    return found


def same(a: float, b: float) -> bool:
    return (math.isnan(a) and math.isnan(b)) or abs(a - b) <= 1e-9


def planted() -> int:
    given = field()
    made = by_loops(given)
    klass, calibre, shown, tail = (
        given["klass"],
        given["calibre_um"],
        given["shown"],
        given["tail"],
    )
    faults: list[str] = []

    def hold(what: str, got: object, asked: object) -> None:
        fine = same(got, asked) if isinstance(asked, float) else got == asked  # type: ignore[arg-type]
        if not fine:
            faults.append(f"{what}: {got!r}, by hand {asked!r}")

    # counted by hand, held against the loops
    of_class = klass > 0
    hold("class voxels", int(of_class.sum()), 944)
    hold("voxels no scan shows (I)", int((of_class & ~shown).sum()), 21)
    hold("voxels in the mask that are P", int((made["under"] & of_class & shown).sum()), 110)
    hold("A1 lower sample not under", bool(made["under"][3, 5, 5]), False)
    hold("vein right under an artery is under", bool(made["under"][4, 2, 5]), True)
    hold("artery W under vein V1 is under", bool(made["under"][12, 2, 20]), True)
    hold("W lower sample: own run starts under V1", bool(made["under"][13, 2, 20]), True)
    hold("capillary of 10.0 um throws the mask", bool(made["under"][15, 28, 5]), True)
    hold("widest above at 15.0 um", float(made["widest"][11, 16, 20]), 15.0)
    hold("widest above at 25.0 um", float(made["widest"][11, 16, 5]), 25.0)
    hold("K artery voxels", int((made["k"] == 1).sum()), 420)
    hold("K vein voxels", int((made["k"] == 2).sum()), 418)
    hold("label lumen pixels", int(made["label_lumen"].sum()), 410)
    hold("label large pixels", int(made["label_large"].sum()), 400)
    hold("label capillary pixels", int(made["label_capillary"].sum()), 10)
    hold(
        "an A-scan whose one class voxel no scan shows",
        bool(made["label_lumen"][28, 28]),
        False,
    )
    for what, place, asked in (
        ("beside a wide and a capillary voxel, each 1 away", (0, 16, 5), 1),
        ("a wide and a capillary voxel, each sqrt(3) away", (1, 17, 5), 1),
        ("a capillary voxel exactly 2 away", (0, 16, 2), 2),
        ("a wide voxel exactly 2 away", (0, 16, 8), 1),
        ("both kinds sqrt(5) away", (0, 18, 5), 3),
        ("both kinds exactly 2 away", (0, 22, 6), 3),
        ("beside a capillary voxel that no scan shows", (0, 28, 27), 2),
    ):
        hold(f"row of a false mark, {what}", int(made["rows"][place]), asked)

    # the masks of the two scorers against the loops
    truth_first = {
        "klass": klass,
        "shown": shown,
        "calibre_um": calibre,
        "under": made["under"],
        "k": made["k"],
        "label_lumen": made["label_lumen"],
        "label_large": made["label_large"],
        "label_capillary": made["label_capillary"],
    }
    rows_first = scores.false_rows(klass)
    widest_first = scores.widest_above(klass, calibre)
    truth_second = scores_second.derive(klass, calibre, given["both"], shown)
    free = ~of_class
    hold(
        "first scorer, rows of false marks",
        bool((rows_first[free] == made["rows"][free]).all()),
        True,
    )
    hold(
        "second scorer, rows of false marks",
        bool((truth_second["rows"][free] == made["rows"][free]).all()),
        True,
    )
    hold(
        "first scorer, widest above", bool(np.array_equal(widest_first, made["widest"])), True
    )
    for name in ("under", "widest", "k", "label_lumen", "label_large", "label_capillary"):
        hold(
            f"second scorer, {name}",
            bool(np.array_equal(truth_second[name], made[name])),
            True,
        )

    # four answers
    rng = np.random.default_rng([20261205, 1])
    everything = np.ones(SHAPE, dtype=bool)
    flat = np.ones(SHAPE[1:], dtype=bool)
    k = made["k"]
    one_kind_artery = (k == 1).any(axis=0) & ~(k == 2).any(axis=0)
    votes = klass == 1
    votes[3, 2:12, 2:12] = False  # A1 called artery at exactly half of its voxels
    votes[8, 16:26, 2:12] = True  # V2 called artery at 100 voxels ...
    votes[9, 16, 2] = True  # ... and one: 101 of 200
    shifted = np.roll(of_class, 1, axis=2)
    answers = {
        "every voxel marked": {
            "lumen_l": everything,
            "lumen_u": everything,
            "artery": everything,
            "tail": everything,
            "artery_2d": flat,
            "p_lumen": flat,
            "p_large": flat,
            "p_capillary": flat,
        },
        "the class, with the voxels no scan shows": {
            "lumen_l": of_class,
            "lumen_u": of_class,
            "artery": klass == 1,
            "tail": tail,
            "artery_2d": one_kind_artery,
            "p_lumen": made["label_lumen"],
            "p_large": made["label_large"],
            "p_capillary": made["label_capillary"],
        },
        "the votes": {
            "lumen_l": shifted,
            "lumen_u": shifted,
            "artery": votes,
            "tail": np.roll(tail, 1, axis=0),
            "artery_2d": votes.any(axis=0),
            "p_lumen": shifted.any(axis=0),
            "p_large": np.roll(made["label_large"], 1, axis=1),
            "p_capillary": np.roll(made["label_capillary"], 1, axis=1),
        },
        "marks by chance": {
            "lumen_l": rng.random(SHAPE) < 0.3,
            "lumen_u": rng.random(SHAPE) < 0.5,
            "artery": rng.random(SHAPE) < 0.5,
            "tail": rng.random(SHAPE) < 0.2,
            "artery_2d": rng.random(SHAPE[1:]) < 0.5,
            "p_lumen": rng.random(SHAPE[1:]) < 0.6,
            "p_large": rng.random(SHAPE[1:]) < 0.4,
            "p_capillary": rng.random(SHAPE[1:]) < 0.1,
        },
    }
    by_hand = {
        "every voxel marked": {
            "L.all": 2 * 923 / (2 * 923 + 14400 - 944),
            "L.all.recall": 1.0,
            "e.L": 0.0,
            "e.U": 0.0,
            "U.10_15.positives": 10.0,
            "U.15_25.positives": 40.0,
            "U.25_up.positives": 60.0,
            "runs.artery": 2.0,
            "runs.vein": 1.0,
            "largest_run_share.artery": 200 / 420,
            "largest_run_share.vein": 200 / 418,
            "K3": (2 * 420 / (838 + 420) + 0.0) / 2,
            "K2": (2 * 180 / (360 + 180) + 0.0) / 2,
            "Kv": 0.5,
            "P.lumen": 2 * 410 / (900 + 410),
            "P.large": 2 * 400 / (900 + 400),
            "P.capillary": 2 * 10 / (900 + 10),
        },
        "the class, with the voxels no scan shows": {
            "L.all": 1.0,
            "L.wide": 1.0,
            "L.capillary": 1.0,
            "U.all": 1.0,
            "U.10_15": 1.0,
            "U.15_25": 1.0,
            "U.25_up": 1.0,
            "e.L": 0.0,
            "K3": 1.0,
            "K3.without_largest": 1.0,
            "K2": 1.0,
            "K2.without_largest": 1.0,
            "Kv": 1.0,
            "P.lumen": 1.0,
            "P.large": 1.0,
            "P.capillary": 1.0,
        },
        "the votes": {"Kv": 0.5, "runs.artery": 2.0, "runs.vein": 1.0},
        "marks by chance": {},
    }
    compared = 0
    largest = 0.0
    for name, answer in answers.items():
        third = scores_by_loops(answer, given, made)
        first = scores.score_volume(answer, truth_first, tail, rows_first, None, widest_first)
        second = scores_second.score(answer, truth_second, tail)
        for key, asked in by_hand[name].items():
            hold(f"{name}: {key} by the loops", float(third[key]), float(asked))
        for key, value in third.items():
            for who, got in (("first scorer", first), ("second scorer", second)):
                if key not in got:
                    faults.append(f"{name}: the {who} gives no {key}")
                    continue
                compared += 1
                if not same(float(got[key]), float(value)):
                    faults.append(f"{name}: {key}: {who} {got[key]!r}, loops {value!r}")
                elif not math.isnan(value):
                    largest = max(largest, abs(float(got[key]) - float(value)))
        print(f"{name}: {len(third)} numbers of the loops held against two scorers")
    print(f"{compared} comparisons, largest difference {largest:.2e}")
    for line in faults:
        print("FAULT " + line)
    print("planted cases: " + ("pass" if not faults else f"{len(faults)} faults"))
    return 1 if faults else 0


def real() -> int:
    cache = HARNESS / "cache_few"
    rows_out = []
    worst = 0.0
    for eye, family, q in ((6001, "random", 0), (6006, "random", 0), (6006, "held", 0)):
        with np.load(cache / "truth" / f"field{eye}.npz", allow_pickle=False) as held:
            truth = {name: held[name] for name in held.files}
        for name in (
            "both",
            "shown",
            "under",
            "label_lumen",
            "label_large",
            "label_capillary",
        ):
            truth[name] = truth[name].astype(bool)
        with np.load(
            cache / "volumes" / family / f"field{eye}_q{q}.npz", allow_pickle=False
        ) as held:
            volume = held["volume"]
            tail = (
                np.unpackbits(held["tail_bits"])[: volume.size]
                .reshape(volume.shape)
                .astype(bool)
            )
        flat = volume.max(axis=0)
        cut = {p: float(np.percentile(volume, p)) for p in (60, 70, 85)}
        cut2 = {p: float(np.percentile(flat, p)) for p in (40, 50, 90)}
        stripes = (np.arange(volume.shape[2]) // 7) % 2 == 0
        answer = {
            "lumen_l": volume >= cut[85],
            "lumen_u": volume >= cut[70],
            "artery": (volume % 2 == 0) ^ stripes[None, None, :],
            "tail": volume >= cut[60],
            "artery_2d": (flat % 2 == 0) ^ stripes[None, :],
            "p_lumen": flat >= cut2[50],
            "p_large": flat >= cut2[90],
            "p_capillary": (flat >= cut2[40]) & (flat < cut2[90]),
        }
        first = scores.score_volume(answer, truth, tail)
        second_truth = scores_second.read_truth(cache / "truth" / f"field{eye}.npz")
        second = scores_second.score(answer, second_truth, tail)
        shared = sorted(set(first) & set(second))
        differ = {}
        for key in shared:
            a, b = float(first[key]), float(second[key])
            if math.isnan(a) and math.isnan(b):
                continue
            if math.isnan(a) != math.isnan(b) or abs(a - b) > 1e-9:
                differ[key] = [a, b]
            else:
                worst = max(worst, abs(a - b))
        missing = [key for key in scores.READ_BY_A_TEST if key not in second]
        rows_out.append(
            {
                "eye": eye,
                "family": family,
                "q": q,
                "instrument_seed": 100 * eye + q,
                "numbers_compared": len(shared),
                "differ_by_more_than_1e-9": differ,
                "read_by_a_test_and_not_given_by_the_second": missing,
                "masks_agree_with_the_file": second_truth["agrees_with_the_file"],
            }
        )
        print(json.dumps(rows_out[-1]))
    print(f"largest difference over the three scans: {worst:.2e}")
    fine = all(
        not row["differ_by_more_than_1e-9"]
        and not row["read_by_a_test_and_not_given_by_the_second"]
        and all(row["masks_agree_with_the_file"].values())
        for row in rows_out
    )
    print("two scorers on three simulated scans: " + ("agree" if fine else "DO NOT AGREE"))
    return 0 if fine else 1


if __name__ == "__main__":
    sys.exit(planted() if sys.argv[1:] == ["planted"] else real())
