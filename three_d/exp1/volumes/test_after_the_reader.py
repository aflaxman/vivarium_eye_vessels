"""Two things that a reader who did not build the maker found unguarded.

1. A plain number in the code in the place of a bound of the table (0.5, 1, 2 are numbers
   that code may hold for other reasons, so the test that keeps numbers out of the code
   passes over them): here every bound under ``checks`` of the table is changed in a copy,
   one at a time, and the verdict or the reading of its check has to follow.
2. The texts under ``assumed`` of the table repeat numbers of its keys in words: here
   every number of every text is held against the keys that it speaks of, so that a
   number that an addendum moves cannot stay behind in a text.
"""

from __future__ import annotations

import copy
import re
import types
from typing import Any, Callable

import numpy as np
import pytest

import checks
import volumes
from test_checks import (
    SHAPE,
    WIDE,
    alike,
    chain_noise,
    laplace,
    planted_scan,
    planted_zones,
)

NOTHING = np.zeros(SHAPE)


def moved(key: str, value: Any) -> dict[str, Any]:
    """The bounds of the checks with one of them changed, in a copy of the table."""
    bounds = copy.deepcopy(checks.limits())
    at = bounds
    *parents, last = key.split(".")
    for name in parents:
        at = at[name]
    assert last in at, f"the table has no bound {key}"
    at[last] = value
    return bounds


def leaves(of: dict[str, Any], before: str = "") -> set[str]:
    found: set[str] = set()
    for name, value in of.items():
        if isinstance(value, dict):
            found |= leaves(value, f"{before}{name}.")
        else:
            found.add(before + name)
    return found


# ----------------------------------------------------------------------------
# one case for every bound: the check follows the table
# ----------------------------------------------------------------------------
def least_voxels(key: str) -> None:
    # C1: one picture in 400 voxels of a pair
    generator = np.random.default_rng(10)
    free = np.zeros(SHAPE)
    free[:, :20, :20] = 0.4
    tail = free * np.broadcast_to(np.exp(generator.normal(0, 0.4, SHAPE[1:])), SHAPE)
    assert checks.c1(tail, free, NOTHING)["pairs_read"] == 0
    found = checks.c1(tail, free, NOTHING, moved(key, 400))
    assert found["pairs_read"] == SHAPE[0] - 1 and not found["passes"]
    # C3 (ii): exact zeros in 400 voxels below the zones
    zone, _ = planted_zones()
    zone[-1, :20, :20] = 2
    noise = np.ones(SHAPE)
    noise[zone == 2] = 0.0
    by_the_table = checks.c3(noise, zone)
    assert not by_the_table["below_the_zones_read"] and by_the_table["passes_ii"]
    found = checks.c3(noise, zone, bounds=moved(key, 400))
    assert found["below_the_zones_read"] and not found["passes_ii"]


def c1_most_correlation(key: str) -> None:
    generator = np.random.default_rng(21)
    free = np.full(SHAPE, 0.4)
    tail = free * np.exp(0.4 * alike(generator, SHAPE, 0.6))
    read = checks.c1(tail, free, NOTHING)["largest_correlation_of_grain"]
    assert 0.3 < read < 0.9
    below = checks.c1(tail, free, NOTHING, moved(key, read - 0.01))
    above = checks.c1(tail, free, NOTHING, moved(key, read + 0.01))
    assert not below["passes"] and above["passes"]
    assert below["limit"] == read - 0.01 and above["limit"] == read + 0.01


def alike_noise() -> tuple[np.ndarray, np.ndarray, np.ndarray, list[np.ndarray]]:
    generator = np.random.default_rng(22)
    zone, whole = planted_zones(WIDE)
    return alike(generator, WIDE, 0.7), zone, whole, chain_noise(generator, WIDE)


def c2_neighbours(key: str) -> None:
    parts = alike_noise()
    read = checks.c2(*parts)["largest_rank_correlation_of_neighbours"]
    below = checks.c2(*parts, bounds=moved(key, read - 0.01))
    above = checks.c2(*parts, bounds=moved(key, read + 0.01))
    assert not below["passes_a"] and not below["passes"] and above["passes_a"]
    assert above["limit_rank_correlation"] == read + 0.01


def c2_three_apart(key: str) -> None:
    parts = alike_noise()
    read = checks.c2(*parts)["largest_rank_correlation_three_apart"]
    below = checks.c2(*parts, bounds=moved(key, read - 0.01))
    above = checks.c2(*parts, bounds=moved(key, read + 0.01))
    assert not below["passes_b"] and not below["passes"] and above["passes_b"]
    assert above["limit_rank_correlation_three_apart"] == read + 0.01
    # also above the table's own bound: a plain 0.5 in the code would refuse this
    lasting = checks.c2(*parts, bounds=moved(key, 0.99))
    assert lasting["passes_b"]
    slow = np.broadcast_to(np.random.default_rng(23).standard_normal(WIDE[1:]), WIDE)
    one_pattern = (slow + 0.2 * parts[0], *parts[1:])
    assert checks.c2(*one_pattern)["largest_rank_correlation_three_apart"] > 0.6
    assert not checks.c2(*one_pattern)["passes_b"]
    assert checks.c2(*one_pattern, bounds=moved(key, 0.99))["passes_b"]


def c2_samples_apart(key: str) -> None:
    parts = alike_noise()
    three, two = checks.c2(*parts), checks.c2(*parts, bounds=moved(key, 2))
    far_3 = three["largest_rank_correlation_three_apart"]
    far_2 = two["largest_rank_correlation_three_apart"]
    assert far_2 > far_3 + 0.05
    assert {row["samples"][1] - row["samples"][0] for row in two["pairs"]} == {1, 2}
    assert {row["samples"][1] - row["samples"][0] for row in three["pairs"]} == {1, 3}
    between = moved("C2.most_rank_correlation_three_apart", (far_2 + far_3) / 2)
    assert checks.c2(*parts, bounds=between)["passes_b"]
    between["C2"]["samples_apart_of_the_second_bound"] = 2
    assert not checks.c2(*parts, bounds=between)["passes_b"]


def c2_least_a_scans(key: str) -> None:
    # one pattern through zones of 48 x 48 = 2,304 A-scans
    generator = np.random.default_rng(13)
    (zone, whole), of_chain = planted_zones(), chain_noise(generator)
    one_pattern = np.broadcast_to(laplace(generator, SHAPE[1:]), SHAPE)
    by_the_table = checks.c2(one_pattern, zone, whole, of_chain)
    assert by_the_table["pairs_of_neighbours_read"] == 0 and by_the_table["passes_a"]
    found = checks.c2(one_pattern, zone, whole, of_chain, bounds=moved(key, 2000))
    assert found["pairs_of_neighbours_read"] > 0 and not found["passes_a"]
    assert found["pairs_three_apart_read"] > 0 and not found["passes_b"]
    assert found["least_a_scans_of_a_pair"] == 2000


def weaker_than_the_chain(
    share: float, times: float = 1.0
) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[np.ndarray]]:
    """Noise whose largest value over each zone is ``share`` of the chain's zone noise at
    every A-scan (times a factor on all of it)."""
    generator = np.random.default_rng(24)
    (zone, whole), of_chain = planted_zones(), chain_noise(generator)
    noise = np.full(SHAPE, -1.0)
    noise[0] = share * of_chain[0]
    noise[SHAPE[0] // 2] = share * of_chain[1]
    return times * noise, zone, whole, of_chain


def c2_zone_noise_within(key: str) -> None:
    parts = weaker_than_the_chain(0.93)
    by_the_table = checks.c2(*parts)
    assert by_the_table["passes_c"]
    assert by_the_table["zone_noise"][1]["mean_over_chain"] == pytest.approx(0.93)
    found = checks.c2(*parts, bounds=moved(key, 0.05))
    assert not found["passes_c"] and not found["passes"] and found["limit_zone_noise"] == 0.05
    assert checks.c2(*weaker_than_the_chain(0.8), bounds=moved(key, 0.25))["passes_c"]


def c2_noise_over_f(key: str) -> None:
    parts = weaker_than_the_chain(0.93, times=2.0)
    assert checks.c2(*parts, factor=2.0)["passes_c"]
    found = checks.c2(*parts, factor=2.0, bounds=moved(key, False))
    assert not found["passes_c"] and found["noise_divided_by"] == 1.0


def c2_asked_of_noise_family(key: str) -> None:
    noise, zone, whole, of_chain = weaker_than_the_chain(0.5)
    made = types.SimpleNamespace(
        tail=NOTHING,
        tail_free=NOTHING,
        flow=NOTHING,
        noise=noise,
        zone=zone,
        zone_whole=whole,
        chain={"zone_noise": of_chain},
        signal=np.maximum(noise, 0.0),
        tail_label=np.zeros(SHAPE, dtype=bool),
        shown=np.ones(SHAPE, dtype=bool),
        physics={"f": 1.0, "noise_family": "normal"},
    )
    klass = np.zeros(SHAPE, dtype=np.uint8)
    by_the_table = checks.run(made, klass)["C2"]
    assert not by_the_table["zone_noise_asked"] and by_the_table["passes_c"]
    found = checks.run(made, klass, moved(key, "normal"))["C2"]
    assert found["zone_noise_asked"] and not found["passes_c"] and not found["passes"]


def c3_least_share(key: str) -> None:
    zone, _ = planted_zones()
    noise = np.ones(SHAPE)
    noise[5, :, :29] = 0.0  # 19 of 48 columns of sample 5 keep noise: a share of 0.396
    assert checks.c3(noise, zone)["passes_i"]
    found = checks.c3(noise, zone, bounds=moved(key, 0.5))
    assert not found["passes_i"] and found["samples_that_fail"] == [5]
    assert found["least_share_asked"] == 0.5


def c3_most_share_below(key: str) -> None:
    zone, _ = planted_zones()
    zone[-1] = 2
    noise = np.ones(SHAPE)
    noise[-1, :4, :] = 0.0  # 4 of 48 rows below the zones: a share of 0.083
    by_the_table = checks.c3(noise, zone)
    assert by_the_table["below_the_zones_read"] and by_the_table["passes_ii"]
    found = checks.c3(noise, zone, bounds=moved(key, 0.05))
    assert not found["passes_ii"] and not found["passes"]
    assert found["limit_share_below_the_zones_with_noise_exactly_0"] == 0.05


def c4_same_within(key: str) -> None:
    # every sample 1.5 % above the one over it, and all of it tail
    generator = np.random.default_rng(25)
    top = generator.uniform(0.5, 1.0, SHAPE[1:])
    signal = np.stack([top * 1.015**sample for sample in range(SHAPE[0])])
    parts = (
        signal,
        np.ones(SHAPE, dtype=bool),
        np.zeros(SHAPE, dtype=np.uint8),
        np.ones(SHAPE, dtype=bool),
    )
    by_the_table = checks.c4(*parts)
    assert by_the_table["dice_of_the_rule_on_the_tail_label"] == 1.0
    assert not by_the_table["passes"]
    found = checks.c4(*parts, bounds=moved(key, 0.01))
    assert found["dice_of_the_rule_on_the_tail_label"] == 0.0 and found["passes"]


def c4_least_values(key: str) -> None:
    # copies below 0.02 V: only the rule without a least value finds them
    signal, tail, klass, could = planted_scan(copies=True)
    faint = signal.copy()
    faint[2:] = np.where(tail[2:], 0.019 * faint[2:] / faint[2:].max(), faint[2:])
    by_the_table = checks.c4(faint, tail, klass, could)
    assert len(by_the_table["forms"]) == 2 and not by_the_table["passes"]
    found = checks.c4(faint, tail, klass, could, bounds=moved(key, [0.02]))
    assert [form["least_value_v"] for form in found["forms"]] == [0.02]
    assert found["dice_of_the_rule_on_the_tail_label"] < 0.1


def c4_most_dice(key: str) -> None:
    parts = planted_scan(copies=False)
    by_the_table = checks.c4(*parts)
    read = by_the_table["dice_of_the_rule_on_the_tail_label"]
    assert by_the_table["passes"] and read < 0.2
    at, above = checks.c4(*parts, bounds=moved(key, read)), checks.c4(
        *parts, bounds=moved(key, read + 0.01)
    )
    assert not at["passes"] and above["passes"] and above["limit_dice"] == read + 0.01
    # also above the table's own bound: a plain 0.5 in the code would refuse this
    copies = planted_scan(copies=True)
    lifted = moved(key, 1.01)
    lifted["C4"]["most_lift_of_l"] = 2.0
    assert not checks.c4(*copies)["passes"] and checks.c4(*copies, bounds=lifted)["passes"]


def c4_most_lift(key: str) -> None:
    parts = planted_scan(copies=False)
    read = checks.c4(*parts)["lift_of_l"]
    at, above = checks.c4(*parts, bounds=moved(key, read)), checks.c4(
        *parts, bounds=moved(key, read + 0.01)
    )
    assert not at["passes"] and above["passes"] and above["limit_lift"] == read + 0.01


def c4_percentiles(key: str) -> None:
    parts = planted_scan(copies=False)
    by_the_table = checks.c4(*parts)
    high = checks.c4(*parts, bounds=moved(key, [99.9, 99.99, 2]))
    # planted voxels, not an eye: the level search follows the table's percentiles
    assert high["l_of_the_best_threshold"] < by_the_table["l_of_the_best_threshold"] - 0.1


def c5_modules(key: str) -> None:
    assert not checks.c5("import truth\n")["passes"]
    assert checks.c5("import truth\n", bounds=moved(key, ["elsewhere"]))["passes"]
    assert not checks.c5("import elsewhere\n", bounds=moved(key, ["elsewhere"]))["passes"]


def c5_words(key: str) -> None:
    source = 'import json\nmodule = __import__("tr" + "uth")\n'
    assert not checks.c5(source)["passes"]
    assert checks.c5(source, bounds=moved(key, []))["passes"]
    assert not checks.c5("import json\nload_it()\n", bounds=moved(key, ["load_it"]))["passes"]


def c5_directory(key: str) -> None:
    opened = ["/somewhere/truth/arrays/field1.npz"]
    assert not checks.c5("import json\n", [], opened)["passes"]
    assert checks.c5("import json\n", [], opened, bounds=moved(key, "elsewhere"))["passes"]
    assert not checks.c5("import json\n", [], opened, bounds=moved(key, "arrays"))["passes"]


CASES: dict[str, Callable[[str], None]] = {
    "least_voxels": least_voxels,
    "C1.most_correlation_of_grain": c1_most_correlation,
    "C2.most_rank_correlation": c2_neighbours,
    "C2.most_rank_correlation_three_apart": c2_three_apart,
    "C2.samples_apart_of_the_second_bound": c2_samples_apart,
    "C2.least_a_scans": c2_least_a_scans,
    "C2.zone_noise_within": c2_zone_noise_within,
    "C2.asked_of_noise_family": c2_asked_of_noise_family,
    "C2.noise_over_f": c2_noise_over_f,
    "C3.least_share_of_the_fullest_inner_sample": c3_least_share,
    "C3.most_share_below_the_zones_with_noise_exactly_0": c3_most_share_below,
    "C4.same_within": c4_same_within,
    "C4.least_values_v": c4_least_values,
    "C4.most_dice_on_tail": c4_most_dice,
    "C4.most_lift_of_l": c4_most_lift,
    "C4.threshold_percentiles": c4_percentiles,
    "C5.modules_of_the_truth": c5_modules,
    "C5.words_of_an_import_by_a_name": c5_words,
    "C5.directory_of_the_truth": c5_directory,
}


def test_every_bound_of_the_checks_has_a_case_that_moves_it() -> None:
    assert leaves(checks.limits()) == set(CASES)


@pytest.mark.parametrize("key", sorted(CASES))
def test_a_bound_changed_in_a_copy_of_the_table_moves_its_check(key: str) -> None:
    CASES[key](key)


# ----------------------------------------------------------------------------
# the texts under ``assumed`` against the keys that they speak of
# ----------------------------------------------------------------------------
REFERENCES = re.compile(r"addendum \d+|[Vv]ersion \d+|specification's \d+\.\d+")
NUMBER = re.compile(r"(?<![A-Za-z_.\d,])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")

# For every text: the keys of the table whose numbers it gives, numbers that follow from
# keys, and the numbers that are of no key, each with what it is.
QUOTED: dict[str, dict[str, Any]] = {
    "W_um": {
        "keys": ["families.fixed.W_um", "draws.W_um.range.random", "draws.W_um.range.held"],
        "others": {30.2: "the width measured for the split (addendum 1, B.3)"},
    },
    "G_um": {
        "keys": ["families.fixed.G_um", "draws.G_um.range"],
        "others": {2.0: "the square in the form of the correlation"},
    },
    "tail_by_calibre": {
        "keys": [
            "constants.calibre_of_tail_weight_um",
            "families.fixed.m",
            "families.fixed.c_um",
            "draws.m.range.random",
            "draws.c_um.range",
        ],
        "others": {
            1.0: "the 1 of the form of the weight",
            37.5: "the constant of version 2, which is no longer in the table",
        },
    },
    "most_tail_weight": {
        "keys": ["constants.most_tail_weight"],
        "derived": [
            lambda table: round(
                table["constants"]["tail_weight"] * table["draws"]["m"]["range"]["held"][1], 2
            )
        ],
    },
    "one_weight": {"keys": ["draws.m.range.held"]},
    "D_um": {"keys": ["families.fixed.D_um", "draws.D_um.range", "draws.no_fade.chance"]},
    "layer_brightness": {"keys": []},
    "noise": {"keys": []},
    "count_below_the_outer_zone": {"keys": []},
    "noise_along_depth": {
        "keys": [
            "families.fixed.noise_r",
            "families.fixed.noise_p",
            "draws.noise_anew.chance",
            "draws.noise_r.range",
            "draws.noise_p.range",
        ]
    },
    "f": {"keys": ["families.fixed.f", "draws.f.range"]},
    "smoothing": {"keys": []},
    "bytes": {
        "keys": [],
        "derived": [lambda table: table["constants"]["byte_levels"] + 1],
        "others": {0.0: "the dark end of the grey scale"},
    },
    "random_notail": {"keys": ["families.random.number", "families.random_notail.m"]},
}


def numbers_of(text: str) -> set[float]:
    """Every number that a text gives, without the numbers of an addendum, of a version
    or of a section that it names."""
    return {
        float(token.replace(",", "")) for token in NUMBER.findall(REFERENCES.sub(" ", text))
    }


def at(table: dict[str, Any], key: str) -> Any:
    value: Any = table
    for name in key.split("."):
        value = value[name]
    return value


def numbers_by_the_keys(table: dict[str, Any], name: str) -> set[float]:
    spoken = QUOTED[name]
    found = {float(value) for value in spoken.get("others", {})}
    for key in spoken["keys"]:
        value = at(table, key)
        found |= {float(one) for one in (value if isinstance(value, list) else [value])}
    return found | {float(make(table)) for make in spoken.get("derived", [])}


def texts_behind(table: dict[str, Any]) -> list[str]:
    """The texts under ``assumed`` whose numbers are not those of their keys."""
    return [
        name
        for name, text in table["assumed"].items()
        if numbers_of(text) != numbers_by_the_keys(table, name)
    ]


def test_the_texts_under_assumed_give_the_numbers_of_their_keys() -> None:
    table = volumes.numbers()
    assert set(table["assumed"]) == set(QUOTED)
    assert numbers_of("9 to 40 um (addendum 1, B.3), 3,000 um; exp(-35 / c); R0; 0.5") == {
        9.0,
        40.0,
        3000.0,
        35.0,
        0.5,
    }
    assert texts_behind(table) == []


def test_a_number_that_moves_under_a_key_leaves_its_text_behind() -> None:
    table = volumes.numbers()
    tried = 0
    for name, spoken in QUOTED.items():
        for key in spoken["keys"]:
            value = at(table, key)
            for place in range(len(value)) if isinstance(value, list) else [None]:
                changed = copy.deepcopy(table)
                *parents, last = key.split(".")
                holder = changed
                for parent in parents:
                    holder = holder[parent]
                if place is None:
                    holder[last] = holder[last] + 0.37
                else:
                    holder[last][place] = holder[last][place] + 0.37
                assert name in texts_behind(changed), f"{key} moved and {name} did not see it"
                tried += 1
    assert tried == 34
