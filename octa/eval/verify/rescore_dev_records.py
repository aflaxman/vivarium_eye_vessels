"""Item 3, by content: are the images that the development records name the images that were scored?

    python -I rescore_dev_records.py

For every record of eval/runs_dev/ the scores are made again on the real TRAINING and VALIDATION images, read with my
own loader (verify/own_filter_search.py: own paths, own split table), and compared per image with the record:
  filter records       my own filter code with the record's parameters; own Dice or own centre-line F1
  simulated records    the saved weights (eval/weights/, simulated images only), the harness's network definition, my own
                       standardisation and prediction, the record's threshold, own Dice or own centre-line F1
A record that had scored another image under one of these names (a test image, say) would not come out again.
For the weights of the networks the same is done on the TEST images and set against the test-part record, to show
that the two kinds of record hold different images and that each holds its own.
Nothing is trained and nothing is written but verify/out/rescore_dev_records.json (numbers only).
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import torch
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
sys.path.insert(0, str(HERE))
import own_filter_search as own  # noqa: E402  (my loaders, filters and scores)

sys.path.insert(0, str(EVAL / "code"))
import models  # noqa: E402  (the harness's network definitions: needed to read its weight files)

torch.set_num_threads(1)
KIND = own.KIND


def dev_samples(test: str) -> list[dict]:
    return own.load(test, "train") + own.load(test, "val")


_CACHE: dict[tuple[str, str], list[dict]] = {}


def samples(test: str, part: str) -> list[dict]:
    if (test, part) not in _CACHE:
        _CACHE[(test, part)] = dev_samples(test) if part == "dev" else own.load(test, "test")
    return _CACHE[(test, part)]


def primary(pred: np.ndarray, s: dict, kind: str) -> float:
    valid = s["valid"]
    if valid is not None:
        pred = pred & valid
    if kind == "mask":
        return own.own_dice(pred, s["target"] if valid is None else s["target"] & valid)
    centre = s["centre"] if valid is None else s["centre"] & valid
    return own.own_cl(skeletonize(pred) if pred.any() else pred, centre)[0]


@torch.no_grad()
def probabilities(model: torch.nn.Module, s: dict) -> np.ndarray:
    """Vessel probability per pixel: the image standardised with the mean and SD of its valid pixels, zero outside them."""
    x = s["image"].astype(np.float32)
    v = s["valid"]
    vals = x[v] if v is not None else x
    x = (x - float(vals.mean())) / (float(vals.std()) + 1e-6)
    if v is not None:
        x = np.where(v, x, 0.0).astype(np.float32)
    t = torch.from_numpy(np.ascontiguousarray(x[None, None]))
    return torch.sigmoid(models.forward_padded(model, t))[0, 0].numpy()


def compare(rec: dict, got: list[float], sids: list[str]) -> dict:
    key = rec["primary"]
    theirs = [r[key] for r in rec["per_image"]]
    their_ids = [r["sid"] for r in rec["per_image"]]
    d = [abs(a - b) for a, b in zip(got, theirs)] if len(got) == len(theirs) else [float("inf")]
    return {"n": len(theirs), "same_ids_in_the_same_order": their_ids == sids, "largest_difference_per_image": max(d), "images_that_differ_by_more_than_1e-6": int(sum(x > 1e-6 for x in d)),
            "mean_record": float(np.mean(theirs)), "mean_mine": float(np.mean(got))}


def main() -> int:
    out = {}
    t0 = time.perf_counter()
    for p in sorted((EVAL / "runs_dev").glob("*.json")):
        rec = json.loads(p.read_text())
        test = rec["test_set"]
        kind = KIND[test]
        dev = samples(test, "dev")
        sids = [s["sid"] for s in dev]
        if rec["stage"] == "filter_dev":
            params = {k: (tuple(v) if isinstance(v, list) else v) for k, v in rec["params"].items()}
            own._EIG.clear()
            got = []
            for i, s in enumerate(dev):
                im = own.prepared(s)
                mp = own.adaptive(im, **params) if rec["method"] == "adaptive_threshold" else own.vesselness(i, im, **params)
                got.append(primary(own.without_small(mp > rec["cut"], rec["min_size"]), s, kind))
            out[rec["name"]] = compare(rec, got, sids)
        else:
            w = EVAL / "weights" / (rec["name"].replace("dev__sim__", "") + ".pt")
            model = models.build(rec["net"])
            model.load_state_dict(torch.load(w, map_location="cpu", weights_only=True))
            model.eval()
            got = [primary(probabilities(model, s) >= rec["threshold"], s, kind) for s in dev]
            res = compare(rec, got, sids)
            # the same weights on the test images, against the test-part record of the same network (where there is one)
            tp = EVAL / "runs" / (rec["name"].replace("dev__", "") + ".json")
            if tp.exists():
                trec = json.loads(tp.read_text())
                tst = samples(test, "test")
                tgot = [primary(probabilities(model, s) >= trec["threshold"], s, kind) for s in tst]
                res["test_part_record"] = compare(trec, tgot, [s["sid"] for s in tst])
            out[rec["name"]] = res
        r = out[rec["name"]]
        print(f"{rec['name']:52s} {r['n']:3d} images, ids {'same' if r['same_ids_in_the_same_order'] else 'DIFFER'}, largest difference {r['largest_difference_per_image']:.2e}, "
              f"differ > 1e-6: {r['images_that_differ_by_more_than_1e-6']}; mean {r['mean_record']:.6f} / mine {r['mean_mine']:.6f}"
              + (f"   | test record: largest difference {r['test_part_record']['largest_difference_per_image']:.2e}, differ > 1e-6: "
                 f"{r['test_part_record']['images_that_differ_by_more_than_1e-6']} of {r['test_part_record']['n']}" if "test_part_record" in r else ""), flush=True)
        (HERE / "out" / "rescore_dev_records.json").write_text(json.dumps(out, indent=1))
    print(f"done in {time.perf_counter() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
