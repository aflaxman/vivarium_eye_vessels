"""Checks C1, C2 (c) and C3 (ii) of addendum 1 (B.6) by lines of this script, beside the
maker's own, at two corners that nobody ran on these fields, and the identity of B.5 (the
largest part over the samples that take part in a zone is the zone's value).

    corner_c1_c2c.py OUT_JSON FIELD[,FIELD...]

FIELD is a simulated eye 6002 to 6006 or a tube field of ``harness/cache_few/tubes``
(7001, 7006); scan 0. Never a test eye. The maker's table is changed in memory only.
Corner 1 (amendment A17, point 1): the fixed family's numbers with r = 0.9, p = 1.75.
Corner 2: the random family where C1 read highest on eye 6001 (W 40, G 40, m 0.3, c 100,
D 3,000, f 2, largest value, r 0.9, p 1.75). For eyes 6002 and 6004 also the stack as
built, which the maker's second pass did not run there. No truth file is opened and no
method is scored.
"""

from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

EXP = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(EXP / "volumes"))
import checks  # noqa: E402
import trial_eyes  # noqa: E402
import volumes  # noqa: E402

TEST_EYES = (6007, 6008)
Q = 0
CORNER_1 = dict(noise_anew=False, noise_r=0.9, noise_p=1.75)
CORNER_2 = dict(
    W_um=40.0,
    G_um=40.0,
    m=0.3,
    c_um=100.0,
    no_fade=False,
    D_um=3000.0,
    f=2.0,
    composition="max",
    noise_anew=False,
    noise_r=0.9,
    noise_p=1.75,
)


def pearson(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def own_c1(made: Any) -> dict[str, Any]:
    tail, free, flow = (
        made.tail.astype(np.float64),
        made.tail_free.astype(np.float64),
        made.flow.astype(np.float64),
    )
    found = []
    for s in range(tail.shape[0] - 1):
        label = (
            (tail[s] > 0)
            & (tail[s + 1] > 0)
            & (free[s] > 0)
            & (free[s + 1] > 0)
            & (tail[s] > flow[s])
            & (tail[s + 1] > flow[s + 1])
        )
        if int(label.sum()) >= 500:
            found.append(
                pearson(
                    tail[s][label] / free[s][label], tail[s + 1][label] / free[s + 1][label]
                )
            )
    return {
        "pairs_read": len(found),
        "largest": round(max(found), 4) if found else None,
        "least": round(min(found), 4) if found else None,
    }


def own_c2c(made: Any) -> list[dict[str, Any]]:
    scaled = made.noise.astype(np.float64) / float(made.physics.get("f") or 1.0)
    rows = []
    for zone in (0, 1):
        centred = made.zone == zone
        has = centred.any(axis=0)
        largest = np.maximum(np.where(centred, scaled, -np.inf).max(axis=0)[has], 0.0)
        chain = np.asarray(made.chain["zone_noise"][zone], dtype=np.float64)[has]
        rows.append(
            {
                "zone": ["inner", "outer"][zone],
                "a_scans": int(has.sum()),
                "mean_over_chain": round(float(largest.mean() / chain.mean()), 4),
                "sd_over_chain": round(float(largest.std() / chain.std()), 4),
            }
        )
    return rows


def own_c3ii(made: Any) -> dict[str, Any]:
    below = made.zone == 2
    count = int(below.sum())
    return {
        "voxels_below_the_zones": count,
        "share_with_noise_exactly_0": (
            round(float((made.noise[below] == 0).mean()), 4) if count else None
        ),
    }


def identity(eye: Any, family: str) -> list[dict[str, Any]]:
    found = volumes.scan_numbers(eye.field, Q, family, eye.table)
    by_zone = volumes.noise_by_zone(eye, found)
    code = volumes.zones(eye)["code"]
    rows = []
    for zone in (0, 1):
        parts, own = by_zone["parts"][zone], by_zone["zone_value"][zone]
        has = np.isfinite(own)
        top = parts.max(axis=0)
        where = parts.argmax(axis=0)
        centre = np.take_along_axis(code, where[None], axis=0)[0]
        rows.append(
            {
                "zone": ["inner", "outer"][zone],
                "a_scans": int(has.sum()),
                "largest_difference_of_the_largest_part_and_the_zones_value_v": float(
                    np.abs(top[has] - own[has]).max()
                ),
                "share_of_a_scans_whose_largest_part_lies_in_a_sample_centred_outside": round(
                    float((centre[has] != zone).mean()), 4
                ),
            }
        )
    return rows


def prefix_of(field: int) -> Path:
    if field in TEST_EYES:
        raise ValueError("no test eye")
    if field >= 7000:
        return EXP / "harness" / "cache_few" / "tubes" / f"field{field}"
    return trial_eyes.prefix_of(field)


def row_of(made: Any, name: str) -> dict[str, Any]:
    by_maker_c1 = checks.c1(made.tail, made.tail_free, made.flow)
    by_maker_c2 = checks.c2(
        made.noise,
        made.zone,
        made.zone_whole,
        made.chain["zone_noise"],
        float(made.physics.get("f") or 1.0),
        True,
    )
    by_maker_c3 = checks.c3(made.noise, made.zone, made.signal)
    return {
        "script": "protocol/addendum_work2/attack/corner_c1_c2c.py",
        "field": made.field,
        "q": made.q,
        "family": made.family,
        "what": name,
        "instrument_seed": made.physics["instrument_seed"],
        "generator_seed": made.physics["generator_seed"],
        "numbers": {
            k: made.physics.get(k)
            for k in (
                "W_um",
                "G_um",
                "m",
                "c_um",
                "D_um",
                "f",
                "composition",
                "noise_r",
                "noise_p",
            )
        },
        "C1_here": own_c1(made),
        "C1_by_the_maker": by_maker_c1["largest_correlation_of_grain"],
        "C1_passes_by_the_maker": by_maker_c1["passes"],
        "C2c_here": own_c2c(made),
        "C2c_by_the_maker": [
            [round(z["mean_over_chain"], 4), round(z["sd_over_chain"], 4)]
            for z in by_maker_c2["zone_noise"]
        ],
        "C2_a_b_by_the_maker": [
            by_maker_c2["largest_rank_correlation_of_neighbours"],
            by_maker_c2["largest_rank_correlation_three_apart"],
        ],
        "C2_passes_a_b_c_by_the_maker": [
            by_maker_c2["passes_a"],
            by_maker_c2["passes_b"],
            by_maker_c2["passes_c"],
        ],
        "C3ii_here": own_c3ii(made),
        "C3_passes_i_ii_by_the_maker": [by_maker_c3["passes_i"], by_maker_c3["passes_ii"]],
        "seconds": made.seconds,
    }


def main(out: str, fields: list[int]) -> None:
    table = volumes.numbers()
    rows: list[dict[str, Any]] = []
    for field in fields:
        started = time.time()
        eye = volumes.open_eye(prefix_of(field), field)
        cases = [("fixed", "the fixed family's numbers with r = 0.9, p = 1.75", CORNER_1)]
        cases.append(
            ("random", "W 40, G 40, m 0.3, c 100, D 3,000, f 2, largest value", CORNER_2)
        )
        if field in (6002, 6004):
            cases.append(("as_built", "the stack as built", {}))
        for family, name, numbers in cases:
            changed = copy.deepcopy(table)
            changed["families"][family].update(numbers)
            at = volumes.Eye(eye.field, eye.prefix, eye.scene, changed, eye.kept)
            made = volumes.scan(at, family, Q)
            row = row_of(made, name)
            if family == "fixed":
                row["identity_of_B5"] = identity(at, family)
            rows.append(row)
            print(json.dumps(row), flush=True)
            Path(out).write_text(json.dumps(rows, indent=1) + "\n")
        print(f"field {field}: {time.time() - started:.1f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], [int(v) for v in sys.argv[2].split(",")])
