"""Thresholds, answers and scores of one trained run of experiment 3D-1 (protocol, 4.2,
3.6, 12.6 and 12.7).

    evaluate.py threshold RUN_DIR      # thresholds on the threshold field; role "train"
    evaluate.py test RUN_DIR           # the test eyes, once; role "score"

``threshold`` reads the threshold field of the run's arm in the arm's own family, sets
the five thresholds (L, U and the three labels of P), saves the answers there as packed
bits and writes the part ``threshold`` of ``record.json``. For arm N it does so twice:
on tube field 7006 and, beside, on eye 6006 in the random family. Arm R0 (addendum 1)
has its thresholds from eye 6006 in its own mix: scans 0, 2, 4 with tails and 1, 3, 5
without.

``test`` is the one code path that reads the test eyes. It saves the answers on the test
volumes and writes the part ``test`` of the record. That part is sealed: no script of the
harness prints it before the queue has ended (``print_scores.py`` refuses).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

import data
import nets
import places
import scores
import train

import torch  # noqa: E402

LABELS = ("lumen", "large", "capillary")
TAIL_CUT = 0.5


def load_net(run: Path, arm: str) -> torch.nn.Module:
    net = nets.build(arm)
    net.load_state_dict(torch.load(run / "weights.pt", map_location="cpu", weights_only=True))
    net.eval()
    return net


@torch.no_grad()
def predict(net: torch.nn.Module, image: np.ndarray) -> dict[str, np.ndarray]:
    """The answers of a network on one whole volume (or picture), as probabilities:
    ``lumen``, ``kind`` (artery, vein, capillary; they sum to 1) and, in 3D, ``tail``.
    The input is standardised with its own mean and standard deviation."""
    values = image.astype(np.float32) / 255.0
    x = torch.from_numpy((values - values.mean()) / (float(values.std()) + 1e-6))
    logits = net(x[None, None])[0]
    found = {
        "lumen": torch.sigmoid(logits[0]).numpy(),
        "kind": torch.softmax(logits[1:4], dim=0).numpy(),
    }
    if logits.shape[0] > 4:
        found["tail"] = torch.sigmoid(logits[4]).numpy()
    return found


def projected(found: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """The projected answers of the protocol's 3.6. A 3D network: the largest over the
    samples of p(lumen), of p(lumen) (p(artery) + p(vein)) and of p(lumen) p(capillary),
    and for K2 the larger of the sums over the samples of p(lumen) p(artery) and
    p(lumen) p(vein). A 2D network: the same products at its pixels."""
    lumen, kind = found["lumen"], found["kind"]
    if lumen.ndim == 2:
        return {
            "lumen": lumen,
            "large": lumen * (kind[0] + kind[1]),
            "capillary": lumen * kind[2],
            "artery_2d": kind[0] >= kind[1],
        }
    return {
        "lumen": lumen.max(axis=0),
        "large": (lumen * (kind[0] + kind[1])).max(axis=0),
        "capillary": (lumen * kind[2]).max(axis=0),
        "artery_2d": (lumen * kind[0]).sum(axis=0) >= (lumen * kind[1]).sum(axis=0),
    }


def choose(values: list[float]) -> tuple[float, float]:
    """The threshold with the best mean score; within 0.002 of the best the one nearest
    0.5, the higher on a draw."""
    top = max(values)
    near = [
        (round(abs(cut - 0.5), 9), -cut, cut, value)
        for cut, value in zip(places.THRESHOLDS, values)
        if value >= top - places.THRESHOLD_TIE
    ]
    _, _, cut, value = min(near)
    return cut, value


def marks_of(
    found: dict[str, np.ndarray], flat: dict[str, np.ndarray], cuts: dict[str, float]
) -> dict[str, np.ndarray]:
    """The answers of one volume at the thresholds of a run, as truth values."""
    answer: dict[str, np.ndarray] = {}
    if found["lumen"].ndim == 3:
        answer["lumen_l"] = found["lumen"] >= cuts["L"]
        answer["lumen_u"] = found["lumen"] >= cuts["U"]
        answer["artery"] = found["kind"][0] >= found["kind"][1]
        answer["tail"] = found["tail"] >= TAIL_CUT
    for name in LABELS:
        answer[f"p_{name}"] = flat[name] >= cuts[f"P.{name}"]
    answer["artery_2d"] = flat["artery_2d"]
    return answer


def input_of(arm: str, field: int, family: str, q: int, purpose: str) -> dict[str, Any]:
    """What the network of an arm sees of a scan, and the tail label of the scan."""
    if arm == "2D-P":
        return {"image": data.picture(field, q, purpose), "tail": None}
    scan = data.volume(field, family, q, purpose)
    if arm in places.ARMS_2D:
        return {"image": data.projection(scan["volume"]), "tail": None}
    return {"image": scan["volume"], "tail": scan["tail"]}


def answer_name(arm: str, family: str, field: int, q: int) -> str:
    return f"{'picture' if arm == '2D-P' else family}_field{field}_q{q}.npz"


def set_thresholds(
    run: Path,
    arm: str,
    net: torch.nn.Module,
    field: int,
    family: str | None,
    scans: tuple[int, ...],
    tag: str,
) -> dict[str, Any]:
    """Set the thresholds of a run on one field, save the answers there and return the
    thresholds with the scores at them. ``family`` is one family for all scans, or None
    for the arm's own family scan by scan (arm R0: its mix of scans with and without
    tails)."""
    truth = data.truth(field, "threshold")
    rows = scores.false_rows(truth["klass"])
    widest = scores.widest_above(truth["klass"], truth["calibre_um"])
    families = {q: family or places.family_of(arm, q) for q in scans}
    three = arm in places.ARMS_3D
    names = (["L", "U"] if three else []) + [f"P.{name}" for name in LABELS]
    by_cut: dict[str, list[list[float]]] = {name: [] for name in names}
    for q in scans:
        found = predict(net, input_of(arm, field, families[q], q, "threshold")["image"])
        flat = projected(found)
        of_scan: dict[str, list[float]] = {name: [] for name in names}
        for cut in places.THRESHOLDS:
            if three:
                marks = found["lumen"] >= cut
                of_scan["L"].append(scores.lumen_rows(marks, truth, rows)["all"]["dice"])
                of_scan["U"].append(
                    scores.lumen_rows(marks, truth, rows, truth["under"])["all"]["dice"]
                )
            for name in LABELS:
                of_scan[f"P.{name}"].append(
                    scores.dice_of(flat[name] >= cut, truth[f"label_{name}"])
                )
        for name in names:
            by_cut[name].append(of_scan[name])
    cuts, best = {}, {}
    for name in names:
        cuts[name], best[name] = choose([float(v) for v in np.nanmean(by_cut[name], axis=0)])
    runs = scores.runs_of(truth["k"])
    per_volume = {}
    for q in scans:
        given = input_of(arm, field, families[q], q, "threshold")
        found = predict(net, given["image"])
        answer = marks_of(found, projected(found), cuts)
        name = answer_name(arm, families[q], field, q)
        data.save_answers(run / f"answers_{tag}" / name, answer)
        per_volume[name] = scores.score_volume(
            answer, truth, given["tail"], rows, runs, widest
        )
    return {
        "field": field,
        "family": family or sorted(set(families.values())),
        "scans": list(scans),
        "thresholds": cuts,
        "best_mean_score_in_the_search": best,
        "scores": scores.mean_of(list(per_volume.values())),
        "per_volume": per_volume,
    }


def threshold_sets(arm: str) -> list[tuple[str, int, str | None]]:
    """The threshold sets of an arm: tag, field, family (None: the arm's own, scan by
    scan). Arm N has two (protocol, 4.2)."""
    spec = places.ARMS[arm]
    sets: list[tuple[str, int, str | None]] = [("own", spec["threshold"], None)]
    if arm == "N":
        sets.append(("eye6006", places.EYE_THRESHOLD, "random"))
    return sets


def run_threshold(run: Path, scans: tuple[int, ...] | None = None) -> dict[str, Any]:
    record = json.loads((run / "record.json").read_text())
    arm = record["arm"]
    net = load_net(run, arm)
    began = time.time()
    record["threshold"] = {
        tag: set_thresholds(run, arm, net, field, family, scans or places.SCANS, tag)
        for tag, field, family in threshold_sets(arm)
    }
    record["threshold"]["seconds"] = round(time.time() - began, 1)
    record["threshold"]["written"] = places.utc()
    train.write_record(run, record)
    return record


def depth_over_width_function() -> Any:
    """The frozen helper of gate (iii) of R2, loaded from the protocol's folder after its
    digest was held against the protocol's own."""
    path = places.EXP / "protocol" / "depth_over_width.py"
    if places.sha256_of(path) != places.HELPERS[path.name]:
        raise ValueError(f"{path} is not the file that was frozen with the protocol.")
    spec = importlib.util.spec_from_file_location("depth_over_width", path)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module.depth_over_width


def r2_numbers(
    marks: np.ndarray, truth: dict[str, np.ndarray], helper: Any
) -> dict[str, float]:
    """The three numbers of reading R2 on a simulated volume, from lumen marks alone, with
    the 2D label ``large`` in the place of the official label (protocol, 7.3). The part
    "inside the 3D zone" of (ii) is not built: the truth files hold no zone."""
    layer = truth["layer"]
    under_large = marks & truth["label_large"][None]
    deeper = np.zeros(marks.shape, dtype=bool)
    deeper[1:] = layer[:-1] >= 6
    found = helper(marks, truth["label_large"], places.PITCH_UM, places.SAMPLE_UM)
    return {
        "R2.i.share_below_the_inner_plexiform_surface": scores.ratio(
            (under_large & (layer >= 4)).sum(), under_large.sum()
        ),
        "R2.ii.share_more_than_a_sample_below_the_outer_plexiform": scores.ratio(
            (marks & deeper).sum(), marks.sum()
        ),
        "R2.ii.share_of_a_scans_read": float(deeper.any(axis=0).mean()),
        "R2.iii.depth_over_width": float(found["depth_over_width"]),
        "R2.iii.places": float(found["places"]),
    }


def run_test(
    run: Path,
    fields: tuple[int, ...] | None = None,
    scans: tuple[int, ...] | None = None,
    own_family: bool = True,
) -> dict[str, Any]:
    """The answers and scores of a run on the test volumes: the 12 main ones in the held
    family and, where the arm's family is another, scans 0 and 1 in its own."""
    record = json.loads((run / "record.json").read_text())
    arm = record["arm"]
    net = load_net(run, arm)
    three = arm in places.ARMS_3D
    helper = depth_over_width_function()
    began = time.time()
    own = "picture" if arm == "2D-P" else places.ARMS[arm]["family"]
    wanted = [(places.TEST_FAMILY, q) for q in scans or places.SCANS]
    if own_family and own not in (places.TEST_FAMILY, "picture"):
        wanted += [(own, q) for q in places.OWN_FAMILY_SCANS if scans is None or q in scans]
    sealed: dict[str, Any] = {}
    for tag in [name for name in record["threshold"] if name not in ("seconds", "written")]:
        cuts = record["threshold"][tag]["thresholds"]
        per_volume: dict[str, dict[str, float]] = {}
        for field in fields or places.EYES_TEST:
            truth = data.truth(field, "score")
            rows, runs = scores.false_rows(truth["klass"]), scores.runs_of(truth["k"])
            widest = scores.widest_above(truth["klass"], truth["calibre_um"])
            for family, q in wanted:
                given = input_of(arm, field, family, q, "score")
                found = predict(net, given["image"])
                answer = marks_of(found, projected(found), cuts)
                name = answer_name(arm, family, field, q)
                data.save_answers(run / f"test_answers_{tag}" / name, answer)
                numbers = scores.score_volume(
                    answer, truth, given["tail"], rows, runs, widest
                )
                if three:
                    numbers["area_under_precision_recall.once"] = (
                        scores.area_under_precision_recall(found["lumen"], truth)
                    )
                    numbers.update(r2_numbers(answer["lumen_l"], truth, helper))
                per_volume[name] = numbers
        main = [v for name, v in per_volume.items() if name.startswith(("held_", "picture_"))]
        sealed[tag] = {
            "main": scores.mean_of(main),
            "per_eye": {
                str(field): scores.mean_of(
                    [
                        v
                        for name, v in per_volume.items()
                        if name.startswith(("held_", "picture_")) and f"field{field}_" in name
                    ]
                )
                for field in fields or places.EYES_TEST
            },
            "own_family": scores.mean_of(
                [
                    v
                    for name, v in per_volume.items()
                    if not name.startswith(("held_", "picture_"))
                ]
            ),
            "per_volume": per_volume,
        }
    record["test"] = {
        "sealed_until_the_queue_has_ended": True,
        "seconds": round(time.time() - began, 1),
        "written": places.utc(),
        "by_threshold_set": sealed,
    }
    train.write_record(run, record)
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("what", choices=("threshold", "test"))
    parser.add_argument("run")
    parser.add_argument("--fields", default=None)
    parser.add_argument("--scans", default=None)
    parser.add_argument("--main-only", action="store_true", help="no own-family volumes")
    args = parser.parse_args()
    run = Path(args.run)
    if args.what == "threshold":
        places.guard("train")
        run_threshold(run, train.numbers(args.scans))
        print(f"{run.name}: thresholds set")
    else:
        places.guard("score")
        run_test(
            run, train.numbers(args.fields), train.numbers(args.scans), not args.main_only
        )
        print(f"{run.name}: test volumes answered and scored; the scores are sealed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
