"""The scores of experiment 3D-2.

    evaluate.py answers SET FAMILY RUN ...      counts of the networks RUN (folders of runs/) and, for the
                                                family of the test, of the best method without learning,
                                                on every scan of data/SET_FAMILY -> scores/SET_FAMILY/NAME.npz
    evaluate.py thresholds                      the threshold of every network, from the development scans of
                                                the family that it was taught on -> scores/thresholds.json
    evaluate.py read                            the two questions, from the test scans -> scores/result.json

Counts are kept for all thresholds, by region: "under" (the main one: below another vessel), "under wide"
(below one of 10 um or more) and "all"."""

from __future__ import annotations

import json
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import t as student

import data
from score import Region, over, score

HERE = Path(__file__).resolve().parents[1]
SCORES = Path(os.environ.get("T3D_SCORES", HERE / "scores"))
REGIONS = ("under", "under wide", "all")
NAMES = ("right", "wrong", "found", "wanted", "on", "marked")
SEEDS, SHORT = range(201, 207), range(201, 204)  # the trainings of 16,000 and of 8,000 steps
RULE = "best method without learning"


def _counts(job: tuple) -> dict[str, np.ndarray]:
    """One method on one eye: (regions, names, scans, 255)."""
    name, which, i, rule_file = job
    scans, truth = data.Scans(which), None
    truth = data.truth_of(scans.eyes[i])
    if name == RULE:
        import rules

        numbers = json.loads(Path(rule_file).read_text())["numbers"]
        ask = lambda v: rules.answer(v, numbers)
    else:
        import net

        model = net.load(net.RUNS / name)
        ask = lambda v: net.answer(model, v)
    where = {"under": truth["under"], "under wide": truth["under_wide"], "all": np.ones(data.SHAPE, bool)}
    out = np.zeros((len(REGIONS), len(NAMES), scans.scans, 255), dtype=np.int64)
    for q in range(scans.scans):
        volume, shown = np.asarray(scans.volumes[i, q]), scans.shown(i, q)
        answer = ask(volume)
        for a, region in enumerate(REGIONS):
            c = Region(truth["vessel"], shown, where[region]).counts(answer)
            for b, n in enumerate(NAMES):
                out[a, b, q] = c[n]
    return out


def answers(which: str, names: list[str], rule_file: str) -> None:
    folder = SCORES / which
    folder.mkdir(parents=True, exist_ok=True)
    eyes = data.Scans(which).eyes
    with Pool(int(os.environ.get("JOBS", 2))) as pool:
        for name in names:
            f = folder / f"{name.replace(' ', '_')}.npz"
            if f.exists():
                continue
            got = pool.map(_counts, [(name, which, i, rule_file) for i in range(len(eyes))], chunksize=1)
            np.savez_compressed(f, counts=np.stack(got), eyes=np.array(eyes))
            print(which, name, flush=True)


def curves(which: str, name: str, region: str = "under", what: str = "score") -> np.ndarray:
    """(eyes, scans, 255): the score at every threshold; or "precision", "recall", "overlap" (Dice,
    voxel on voxel: marks one voxel beside a vessel count as false)."""
    with np.load(SCORES / which / f"{name.replace(' ', '_')}.npz") as f:
        c = dict(zip(NAMES, np.moveaxis(f["counts"][:, REGIONS.index(region)], 1, 0)))
    if what == "score":
        return score(c)
    if what == "precision":
        return over(c["right"], c["right"] + c["wrong"])
    if what == "recall":
        return over(c["found"], c["wanted"])
    return over(2.0 * c["on"], c["marked"] + c["wanted"])


def thresholds(names: list[str]) -> dict[str, int]:
    """For each network the threshold (1 to 255) with the best mean score under another vessel over the
    development scans of the family that it was taught on."""
    found = {}
    for name in names:
        mean = curves("dev_" + name.split("_")[0], name).mean(axis=(0, 1))
        found[name] = int(mean.argmax()) + 1
    return found


def half_width(values: np.ndarray, share: float = 0.90) -> float:
    """Half of the range that holds the mean of values like these with the given confidence."""
    n = len(values)
    return float(student.ppf(0.5 + share / 2, n - 1) * values.std(ddof=1) / math.sqrt(n))


def difference(a: np.ndarray, b: np.ndarray | None = None) -> dict[str, float]:
    """The mean of a less that of b and its 90 % range. Arrays are (seeds, eyes), or (eyes) for a method
    without seeds. The range joins two parts by the root of the sum of their squares: that from the seeds
    (each arm its own) and that from the eyes (the differences eye by eye, means over the seeds)."""
    parts, eyes = [], 0.0
    for sign, x in ((1, a), (-1, b)):
        x = np.asarray(x, float)
        eyes = eyes + sign * (x.mean(axis=0) if x.ndim == 2 else x)
        if x.ndim == 2:
            parts.append(half_width(x.mean(axis=1)))
    parts.append(half_width(eyes))
    mean, half = float(eyes.mean()), float(np.sqrt(np.sum(np.square(parts))))
    return {"mean": mean, "low": mean - half, "high": mean + half, "halves": [round(p, 5) for p in parts]}


def at(which: str, name: str, threshold: int, region: str = "under", what: str = "score") -> np.ndarray:
    """The score of every eye (the mean of its scans) at a threshold."""
    return curves(which, name, region, what)[:, :, threshold - 1].mean(axis=1)


def word_of_the_first(d: dict[str, float]) -> str:
    if d["low"] > 0.05:
        return "clearly better"
    if d["low"] > 0:
        return "better"
    if d["high"] < 0:
        return "worse"
    return "no better" if d["high"] < 0.02 else "open"


def word_of_the_second(d: dict[str, float]) -> str:
    if d["high"] < 0.05:
        return "small cost"
    return "large cost" if d["low"] > 0.05 else "open"


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "answers":
        names = sys.argv[4:] + ([RULE] if sys.argv[3] == "held" else [])
        answers(f"{sys.argv[2]}_{sys.argv[3]}", names, str(HERE / "runs" / "rules.json"))
    elif what == "thresholds":
        names = sorted(p.stem for f in ("random", "held") for p in (SCORES / f"dev_{f}").glob(f"{f}_s*.npz"))
        (SCORES / "thresholds.json").write_text(json.dumps(thresholds(names), indent=1))
        print((SCORES / "thresholds.json").read_text())
    elif what == "read":
        cut = json.loads((SCORES / "thresholds.json").read_text())
        rule = json.loads((HERE / "runs" / "rules.json").read_text())["threshold"]
        runs = {
            f"{f}{more}": [f"{f}_s{s}{more}" for s in seeds]
            for f in ("random", "held")
            for more, seeds in (("", SEEDS), ("_8000", SHORT))
        }
        result: dict = {"thresholds": cut, "threshold of the rule": rule}
        for region in REGIONS:
            for kind in ("score", "overlap", "precision", "recall"):
                arm = {
                    a: np.stack([at("test_held", n, cut[n], region, kind) for n in names])
                    for a, names in runs.items()
                }
                best = at("test_held", RULE, rule, region, kind)
                one, two = difference(arm["random"], best), difference(arm["held"], arm["random"])
                result[f"{region}, {kind}"] = {
                    "random": float(arm["random"].mean()),
                    "held": float(arm["held"].mean()),
                    "without learning": float(best.mean()),
                    "random less without learning": one,
                    "held less random": two,
                    "held less without learning": difference(arm["held"], best),
                    "what 16,000 steps give over 8,000": {
                        f: float(arm[f][: len(SHORT)].mean() - arm[f + "_8000"].mean())
                        for f in ("random", "held")
                    },
                    "by eye": {
                        **{a: v.mean(axis=0).tolist() for a, v in arm.items()},
                        "without learning": best.tolist(),
                    },
                    "by seed": {a: v.mean(axis=1).tolist() for a, v in arm.items()},
                }
        first, second = (
            result["under, score"][k] for k in ("random less without learning", "held less random")
        )
        result["first question"], result["second question"] = word_of_the_first(first), word_of_the_second(
            second
        )
        (SCORES / "result.json").write_text(json.dumps(result, indent=1))
        print(
            json.dumps(
                {k: result[k] for k in ("first question", "second question", "under, score")}, indent=1
            )
        )
