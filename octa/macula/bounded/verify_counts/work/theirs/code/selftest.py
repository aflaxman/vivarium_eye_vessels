"""My own measuring functions (measure.tail, measure.held, measure.table_moves, measure.labels) on cases whose
answer is known, and against numbers that the check and the study wrote down for the development eyes.

    py.sh code/selftest.py     -> prints one line per test; exits with an error if one fails
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

import measure
from common import CHECK, WORK


def nodes_of(rows: list[tuple], traits: dict | None = None) -> pd.DataFrame:
    """rows: (x, y, parent, radius_mm, vtype, site)."""
    table = pd.DataFrame(rows, columns=["x", "y", "parent", "radius", "vtype", "site"])
    table["flow"] = 1.0
    table.attrs["anat"] = {"eye": traits or {"caliber": 1.0, "vein_to_artery": 1.0}}
    return table


def check(name: str, got, want, tol: float = 1e-9) -> None:  # noqa: ANN001
    ok = (got is None and want is None) or (
        got is not None and want is not None and (got == want if isinstance(want, (bool, int, str)) else abs(got - want) <= tol)
    )
    print(("ok   " if ok else "FAIL ") + f"{name}: got {got}, want {want}", flush=True)
    if not ok:
        raise SystemExit(1)


# 1. the tail, on a table drawn by hand
hand = nodes_of(
    [
        (3.0, 0.0, -1, 0.030, 1, 0),  # arterial root
        (1.0, 0.0, 0, 0.025, 1, 1),  # 50 um, comes to 1.0 mm
        (0.5, 0.5, 1, 0.0225, 1, 2),  # 45 um, nearest point (0.5, 0.5): 0.7071 mm
        (0.3, 0.3, 2, 0.010, 1, 3),  # 20 um, comes to 0.4243 mm
        (0.0, 2.0, -1, 0.040, 2, 4),  # venous root
        (0.0, 1.2, 4, 0.031, 2, 5),  # 62 um, comes to 1.2 mm
    ]
)
t = measure.tail(hand)
check("tail: nearest row of 40 um and more", t["nearest_ge40_mm"], math.sqrt(0.5))
check("tail: nearest row of 50 um and more", t["nearest_ge50_mm"], 1.0)
check("tail: nearest row of 60 um and more", t["nearest_ge60_mm"], 1.2)
check("tail: widest row within 0.6 mm", t["widest_within_0.6_um"], 20.0)
check("tail: widest row within 0.8 mm", t["widest_within_0.8_um"], 45.0)
check("tail: a row of 40 um within 0.85 mm", t["ge40_within_0.85"], True)
check("tail: a row of 40 um within 0.6 mm", t["ge40_within_0.6"], False)
none = measure.tail(nodes_of([(3.0, 0.0, -1, 0.03, 1, 0), (2.0, 0.0, 0, 0.015, 1, 1)]))
check("tail: no row of 40 um at all", none["nearest_ge40_mm"], None)
check("tail: then none within 0.85 mm", none["ge40_within_0.85"], False)

# 2. the held vessels, on two trees written by hand (six sites in a row, 0.5 mm apart from 0.5 mm)
pts = np.c_[0.5 + 0.5 * np.arange(6), np.zeros(6)]  # distances 0.5 ... 3.0: the last two lie beyond 2.4 mm
att = np.ones(6, bool)
quiet = dict(par_v=np.full(6, -1), flow_v=np.zeros(6), attached_v=np.zeros(6, bool))
u = dict(pts=pts, par_a=np.array([1, 2, 3, 4, 5, -1]), flow_a=np.array([0.2, 0.5, 0.9, 1.4, 2.0, 2.6]), attached_a=att, **quiet)
v = dict(pts=pts, par_a=np.array([1, 3, 3, 4, 5, -1]), flow_a=np.array([0.6, 0.05, 0.85, 1.395, 2.0, 2.6]), attached_a=att, **quiet)
h = measure.held(u, v)["within_2.4"]
check("held: channels of 0.485 mm2 within 2.4 mm in the unchanged eye", h["channels"], 3)  # sites 1, 2, 3
check("held: same parent", h["same_parent"], 2)  # site 1 moved
check("held: flow within 1 %", h["flow_within_1pct"], 1)  # site 3: 1.395 of 1.4
check("held: flow within 10 %", h["flow_within_10pct"], 2)  # site 2: 0.85 of 0.9
check("held: below 0.485", h["below_photo"], 1)  # site 1
check("held: below 0.07 (no row)", h["below_row"], 1)
check("held: new vessels of a photograph", h["new_photo"], 1)  # site 0
check("held: beyond 4 mm nothing", measure.held(u, v)["beyond_4"]["channels"], 0)
check("held: 2.4 to 4 mm, both keep parent and flow", measure.held(u, v)["2.4_to_4"]["flow_to_the_bit"], 1)

# 3. the moves of the node table
a = nodes_of([(3.0, 0.0, -1, 0.03, 1, 0), (3.0, 0.5, 0, 0.02, 1, 1), (5.0, 0.0, 0, 0.02, 1, 2), (1.0, 0.0, 0, 0.01, 1, 3)])
b = nodes_of([(3.0, 0.0, -1, 0.03, 1, 0), (3.0, 0.502, 0, 0.02, 1, 1), (5.0, 0.02, 0, 0.02001, 1, 2), (2.9, 0.0, 0, 0.01, 1, 7)])
m = measure.table_moves(a, b)
check("moves: rows of sites in both", m["site_rows_in_both"], 3)
check("moves: 2.4 to 4 mm, moved over 1 um", m["2.4_to_4"]["moved_over_1um"], 1)
check("moves: 2.4 to 4 mm, moved over 10 um", m["2.4_to_4"]["moved_over_10um"], 0)
check("moves: beyond 4 mm, moved over 10 um", m["beyond_4"]["moved_over_10um"], 1)
check("moves: beyond 4 mm, largest move (um)", m["beyond_4"]["largest_move_um"], 20.0, 1e-6)
check("moves: beyond 4 mm, lumen off by over 1e-9", m["beyond_4"]["lumen_off_over_1e9th"], 1)
check("moves: beyond 4 mm, lumen off by over 1 %", m["beyond_4"]["lumen_off_over_1pct"], 0)
check("moves: rows only in the unchanged table, within 1.5 mm", m["within_1.5"]["rows_only_unchanged"], 1)
check("moves: rows only in the variant, 2.4 to 4 mm", m["2.4_to_4"]["rows_only_variant"], 1)

# 4. the labels: one artery and one vein that cross in the field, one thin vein that crosses but is cut
cross = nodes_of(
    [
        (-1.0, 0.0, -1, 0.01, 1, 0), (1.0, 0.0, 0, 0.01, 1, 1),  # artery of 20 um, 2 mm long
        (0.0, -1.0, -1, 0.01, 2, 2), (0.0, 1.0, 2, 0.008, 2, 3),  # vein of 16 um, 2 mm, crosses it
        (0.5, -1.0, 2, 0.007, 2, 4), (0.5, 1.0, 4, 0.007, 2, 5),  # veins of 14 um: cut at 15 um
    ]
)  # fmt: skip
lab = measure.labels(cross)
check("labels: crossings at the 15 um cut", lab["crossings_15"], 1)
check("labels: kept length at the 15 um cut (mm/mm2)", lab["kept_mm_per_mm2_15"], 4.0 / 9.0)
check("labels: crossings at the 20 um cut", lab["crossings_20"], 0)

# 5. against what the check wrote down for the development eyes (its own code, its own run)
theirs = json.loads((CHECK / "work/wide_near_fovea.json").read_text())
card = json.loads((CHECK / "work/card_14.json").read_text())["eyes"]
worst = worst_card = 0.0
n = 0
for seed in range(6001, 6009):
    for mine, mode in (("U", "base"), ("S", "best")):
        path = WORK / "measure" / f"{seed}__{mine}.json"
        if not path.exists():
            continue
        got = json.loads(path.read_text())
        want = theirs[str(seed)][mode]
        worst = max(worst, abs(got["tail"]["nearest_ge40_mm"] - want["n40"]), abs(got["tail"]["nearest_ge30_mm"] - want["n30"]),
                    abs(got["tail"]["nearest_ge50_mm"] - want["n50"]), abs(got["tail"]["widest_within_0.8_um"] - want["w08"]),
                    abs(got["tail"]["widest_within_0.6_um"] - want["w06"]))  # fmt: skip
        worst_card = max(worst_card, abs(got["card"]["fovea_to_vessel_gt40um_dfd"] - card[str(seed)][mode]["fovea_to_vessel_gt40um_dfd"]),
                         abs(got["card"]["fovea_to_vessel_gt60um_dfd"] - card[str(seed)][mode]["fovea_to_vessel_gt60um_dfd"]))  # fmt: skip
        n += 1
check(f"tail against the check's wide_near_fovea.json, {n} eye-variants: largest difference", worst, 0.0, 1e-9)
check(f"card against the check's card_14.json, {n} eye-variants: largest difference", worst_card, 0.0, 1e-12)

# 6. against the study's table 3.2 (two eyes, 6001 and 6002, the stage that holds): within 1.5 mm 212 channels,
#    78.8 % still 0.485 mm2 and more, 61 new; 1.5 to 2.4 mm: 491 channels, 72.1 %, 49 new; every parent kept
pooled = {}
for seed in (6001, 6002):
    got = json.loads((WORK / "measure" / f"{seed}__S.json").read_text())["held"]
    for zone in ("within_1.5", "1.5_to_2.4"):
        for key, value in got[zone].items():
            pooled[(zone, key)] = pooled.get((zone, key), 0) + value
check("held against the study, within 1.5 mm: channels", pooled[("within_1.5", "channels")], 212)
check("held against the study, within 1.5 mm: same parent", pooled[("within_1.5", "same_parent")], 212)
check("held against the study, within 1.5 mm: still 0.485 mm2", round((212 - pooled[("within_1.5", "below_photo")]) / 212, 3), 0.788)
check("held against the study, within 1.5 mm: new", pooled[("within_1.5", "new_photo")], 61)
check("held against the study, 1.5 to 2.4 mm: channels", pooled[("1.5_to_2.4", "channels")], 491)
check("held against the study, 1.5 to 2.4 mm: still 0.485 mm2", round((491 - pooled[("1.5_to_2.4", "below_photo")]) / 491, 3), 0.721)
check("held against the study, 1.5 to 2.4 mm: new", pooled[("1.5_to_2.4", "new_photo")], 49)
print("all tests passed")
