"""One line per variant over a set of eyes: the numbers by which the free choices were made on the
development eyes. Not a score: every column is one quantity, its mean over the eyes and its worst eye.

    py.sh code/summary.py dev|judge|SEED,SEED,... VARIANT [VARIANT ...]
"""
from __future__ import annotations

import json
import sys

import numpy as np

from common import DEV, JUDGE, WORK


def load(seed: int, name: str) -> dict | None:
    path = WORK / "measure" / f"{seed}__{name}.json"
    return json.loads(path.read_text()) if path.exists() else None


def row(seeds: list[int], name: str) -> dict:
    m = [load(s, name) for s in seeds]
    m = [x for x in m if x is not None]
    if not m:
        return {}
    far = 9.99
    n40 = np.array([x["tail"]["nearest_ge40_mm"] or far for x in m])
    n60 = np.array([x["tail"]["nearest_ge60_mm"] or far for x in m])
    w08 = np.array([x["tail"]["widest_within_0.8_um"] for x in m])
    h = [x["held"]["within_2.4"] for x in m]
    tot = sum(x["channels"] for x in h)
    b = [x["built_for"] for x in m]
    cross = np.array([x["labels"]["crossings_15"] for x in m])
    return {
        "eyes": len(m),
        "inv": sum(x["invariants"]["holds"] for x in m),
        "n40 mean": n40.mean(), "n40 min": n40.min(), "<0.6": int((n40 < 0.6).sum()), "<0.85": int((n40 < 0.85).sum()),
        "n60 min": n60.min(),
        "w08 mean": w08.mean(), "w08 max": w08.max(),
        "card40 2tol": sum(x["card"]["fovea_to_vessel_gt40um_dfd_more_than_two_tolerances_too_near"] for x in m),
        "par%": 100 * sum(x["same_parent"] for x in h) / tot,
        "fl1%": 100 * sum(x["flow_within_1pct"] for x in h) / tot,
        "fl10%": 100 * sum(x["flow_within_10pct"] for x in h) / tot,
        "<photo%": 100 * sum(x["below_photo"] for x in h) / tot,
        "<row%": 100 * sum(x["below_row"] for x in h) / tot,
        "new": sum(x["new_photo"] for x in h) / len(m),
        "thin rad": np.mean([x["thin_directions"]["within_30_deg_of_the_radius_0.8_to_1.5"] for x in m]),
        "thin round": np.mean([x["thin_directions"]["more_than_60_deg_off_the_radius_0.8_to_1.5"] for x in m]),
        "dens .8-1.5": np.mean([x["density"]["mm_per_mm2_0.8_to_1.5"] for x in m]),
        "dens 1.5-2": np.mean([x["density"]["mm_per_mm2_1.5_to_2"] for x in m]),
        "void .8-1.5 %": 100 * np.mean([x["density"]["tissue_farther_than_150um_0.8_to_1.5"] for x in m]),
        "void 1.5-2 %": 100 * np.mean([x["density"]["tissue_farther_than_150um_1.5_to_2"] for x in m]),
        "supply": np.mean([x["supplying"] for x in b]),
        "br/mm": sum(x["side_branches"] for x in b) / sum(x["supplying_length_mm"] for x in b),
        "r0.8": np.mean([x["rows_on_0.8"] for x in b]), "r1.0": np.mean([x["rows_on_1.0"] for x in b]), "r1.2": np.mean([x["rows_on_1.2"] for x in b]),
        "r0.8 15+": np.mean([x["rows_on_0.8_ge15"] for x in b]), "r1.0 15+": np.mean([x["rows_on_1.0_ge15"] for x in b]), "r1.2 15+": np.mean([x["rows_on_1.2_ge15"] for x in b]),
        "straight1.2": np.mean([x["straight_radial_on_1.2"] for x in b]),
        "rms<15": float(np.median(np.concatenate([x["rms_um_lt15"] for x in b]))),
        "rms15-20": float(np.median(np.concatenate([x["rms_um_15to20"] for x in b]))),
        "kept15": np.mean([x["labels"]["kept_mm_per_mm2_15"] for x in m]),
        "cross mean": cross.mean(), "cross min": int(cross.min()), "cross<10": int((cross < 10).sum()), "cross>28": int((cross > 28).sum()),
        "last round": max(x["stage"].get("last_round_with_a_move", 0) for x in m),
        "moved": np.mean([x["stage"].get("moved_all_rounds", 0) for x in m]),
    }


if __name__ == "__main__":
    which = sys.argv[1]
    seeds = DEV if which == "dev" else JUDGE if which == "judge" else [int(s) for s in which.split(",")]
    rows = {name: row(seeds, name) for name in sys.argv[2:]}
    rows = {k: v for k, v in rows.items() if v}
    keys = list(next(iter(rows.values())))
    width = max(len(k) for k in keys)
    print(" " * width, *(f"{name:>9}" for name in rows))
    for key in keys:
        cells = []
        for name in rows:
            v = rows[name][key]
            cells.append(f"{v:9d}" if isinstance(v, (int, np.integer)) else f"{v:9.2f}")
        print(f"{key:<{width}}", *cells)
