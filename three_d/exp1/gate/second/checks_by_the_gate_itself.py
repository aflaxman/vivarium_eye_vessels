"""C1 to C4 a second time, by code of the second gate that shares nothing with
``volumes/checks.py``: scan 0 of eye 6006 (simulated prototype eye; instrument seed
600600; generators numpy.random.default_rng([6006, 0, family number, stream])) in the
families fixed and as built, with the zones read from the scene itself.

    checks_by_the_gate_itself.py ROWS_OF_THE_MAKERS_CHECKS OUT_JSON

Writes each number beside the maker's own and how far the two lie apart. Of C4 the Dice of
the rule on the tail label and the lift are written, never the L of a threshold.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

EXP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(EXP / "volumes"))
import volumes  # noqa: E402

NETWORK = EXP.parents[1] / "octa" / "round3" / "combined" / "networks" / "eye6006_3mm_fovea"
TRUTH = EXP / "harness" / "cache_few" / "truth" / "field6006.npz"


def pearson(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a.astype(np.float64), b.astype(np.float64)
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def mine(eye: volumes.Eye, made: volumes.Scan, klass: np.ndarray, shown: np.ndarray) -> dict:
    samples = made.noise.shape[0]
    tops = 12.5 * np.arange(samples)[:, None, None]
    centres, bottoms = tops + 6.25, tops + 12.5
    zone = [
        (np.maximum(z.top_um, 0.0)[None], np.maximum(z.bottom_um, 0.0)[None])
        for z in eye.scene.zones
    ]
    found: dict = {}
    # C1
    label = (made.tail > made.flow) & (made.tail > 0)
    grain = np.divide(made.tail.astype(np.float64), made.tail_free, out=np.zeros(made.tail.shape), where=made.tail_free > 0)
    worst, pairs = None, 0
    for s in range(samples - 1):
        both = label[s] & label[s + 1] & (made.tail_free[s] > 0) & (made.tail_free[s + 1] > 0)
        if both.sum() >= 500:
            pairs += 1
            value = pearson(grain[s][both], grain[s + 1][both])
            worst = value if worst is None else max(worst, value)
    found["C1"], found["C1_pairs"] = worst, pairs
    # C2 (a), (b)
    f = float(made.physics.get("f") or 1.0)
    scaled = made.noise.astype(np.float64) / f
    for apart, name in ((1, "C2a"), (3, "C2b")):
        worst, pairs = None, 0
        for top, bottom in zone:
            whole = (tops >= top) & (bottoms <= bottom)
            for s in range(samples - apart):
                inside = whole[s] & whole[s + apart]
                if inside.sum() >= 5000:
                    pairs += 1
                    value = pearson(rankdata(scaled[s][inside]), rankdata(scaled[s + apart][inside]))
                    worst = value if worst is None else max(worst, value)
        found[name], found[name + "_pairs"] = worst, pairs
    # C2 (c)
    inner = centres < zone[0][1]
    outer = ~inner & (centres < zone[1][1])
    below = ~inner & ~outer
    found["C2c"] = []
    for number, of_zone in enumerate((inner, outer)):
        has = of_zone.any(axis=0)
        largest = np.maximum(np.where(of_zone, scaled, -np.inf).max(axis=0)[has], 0.0)
        chain = np.asarray(made.chain["zone_noise"][number], dtype=np.float64)[has]
        found["C2c"].append([float(largest.mean() / chain.mean()), float(largest.std() / chain.std())])
    # C3
    share = (made.noise > 0).mean(axis=(1, 2))
    of_inner = [s for s in range(samples) if inner[s].mean() > 0.5]
    found["C3i"] = [float(share.min()), float(0.25 * max(share[s] for s in of_inner))]
    found["C3ii"] = float((made.noise[np.broadcast_to(below, made.noise.shape)] == 0).mean())
    found["C3ii_voxels"] = int(np.broadcast_to(below, made.noise.shape).sum())
    # C4
    signal = made.signal.astype(np.float64)
    of_class = klass > 0
    positive, left_out = of_class & shown, of_class & ~shown

    def best_l(without: np.ndarray | None) -> float:
        best = 0.0
        for level in np.percentile(made.signal, np.linspace(50.0, 99.5, 40)):
            marks = (made.signal > level) & ~left_out
            if without is not None:
                marks &= ~without
            total = int(marks.sum()) + int(positive.sum())
            best = max(best, 2.0 * int((marks & positive).sum()) / total if total else 0.0)
        return best

    plain = best_l(None)
    dices, lifts = [], []
    for least in (0.0, 0.02):
        same = np.zeros(signal.shape, dtype=bool)
        same[:-1] = np.abs(signal[1:] - signal[:-1]) <= 0.02 * np.abs(signal[:-1])
        if least > 0:
            same[:-1] &= signal[:-1] > least
        total = int(same[:-1].sum()) + int(made.tail_label[:-1].sum())
        dices.append(2.0 * int((same[:-1] & made.tail_label[:-1]).sum()) / total if total else 0.0)
        lifts.append(best_l(same) - plain)
    found["C4_dice"], found["C4_lift"] = max(dices), max(lifts)
    return found


def main(rows_path: str, out: str) -> None:
    rows = {(r["family"], r["q"]): r for r in json.load(open(rows_path))}
    eye = volumes.open_eye(NETWORK)
    with np.load(TRUTH, allow_pickle=False) as held:
        klass, shown = held["klass"], held["shown"].astype(bool)
    report = {}
    for family in ("fixed", "as_built"):
        made = volumes.scan(eye, family, 0)
        own = mine(eye, made, klass, shown)
        c = rows[(family, 0)]["checks"]
        theirs = {
            "C1": c["C1"]["largest_correlation_of_grain"], "C1_pairs": c["C1"]["pairs_read"],
            "C2a": c["C2"]["largest_rank_correlation_of_neighbours"], "C2a_pairs": c["C2"]["pairs_of_neighbours_read"],
            "C2b": c["C2"]["largest_rank_correlation_three_apart"], "C2b_pairs": c["C2"]["pairs_three_apart_read"],
            "C2c": [[z["mean_over_chain"], z["sd_over_chain"]] for z in c["C2"]["zone_noise"]],
            "C3i": [c["C3"]["least_share_found"], c["C3"]["least_share_asked"]],
            "C3ii": c["C3"]["below_the_zones_share_with_noise_exactly_0"], "C3ii_voxels": c["C3"]["voxels_below_the_zones"],
            "C4_dice": c["C4"]["dice_of_the_rule_on_the_tail_label"], "C4_lift": c["C4"]["lift_of_l"],
        }
        apart = {}
        for name, value in own.items():
            a, b = np.ravel(np.asarray(value, dtype=np.float64)), np.ravel(np.asarray(theirs[name], dtype=np.float64))
            apart[name] = float(np.abs(a - b).max())
        report[family] = {"by_the_gate": own, "by_the_maker": theirs, "apart": apart,
                          "instrument_seed": made.physics["instrument_seed"], "generator_seed": made.physics["generator_seed"],
                          "volume_sha256": volumes.digests(made)["volume"]}
        print(family, "largest difference between the gate's own number and the maker's:", max(apart.values()), {k: round(v, 12) for k, v in apart.items()})
        print("   by the gate:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in own.items()})
    Path(out).write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
