"""The eight saved networks with NO real label, read again by the checker's own code. Loads PyTorch, trains nothing.

    python -I -B v_zero_probe.py      ->  verify/work/zero_probe.json   (numbers only)

Uses the harness (its guarded loaders, its network, its predict(), its metrics.dice, its choose_threshold) behind the
builder's guards (fd_guards.install(): no test part can be loaded in this process) and the plan block of the addendum
(which file is which start). Nothing of the builder's zero_shot() is used. For each network:
  1. the SHA-256 of its file against the addendum;
  2. reading 1: the Dice of the ten validation images at the threshold of the network's own record, held against that
     record (the tree builder's, the tree check's or the harness's development record) image by image;
  3. reading 2 of the tree experiment: the threshold with the best mean Dice on the 140 real TRAINING images on the
     wider grid (the harness's rule: within 0.002 of the best the one nearest 0.5), and the validation Dice at it;
  4. the Dice of every validation image at every threshold of a fine grid (0.01 to 0.99), and numbers without a
     threshold (soft Dice, cross-entropy, average precision);
  5. for every pair of networks, how far their outputs on the validation images lie apart (mean absolute difference of
     the outputs; Dice between the two masks at 0.5 and at each network's reading-2 threshold).
No picture, no output of a network and no network is written.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import fd_machine  # noqa: E402
import fd_plan  # noqa: E402

FINE = [round(0.01 * i, 2) for i in range(1, 100)]
EXTRA = (0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998)
OUT = fd_paths.REAL_ROOT / "work" / "zero_probe.json"
TEST = "octa500_3m"


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def main() -> int:
    plan, sha = fd_plan.load()
    lock = fd_machine.TorchLock("zero probe of the check")
    if not lock.acquire(timeout_s=1800.0, say=say):
        return 75
    try:
        free, waited = fd_machine.wait_until_free("zero probe of the check", say=say, timeout_s=1800.0)
        if not free:
            return 75
        import fd_guards as guards  # noqa: PLC0415

        guards.install()
        import numpy as np  # noqa: PLC0415
        import datasets  # noqa: PLC0415
        import metrics  # noqa: PLC0415
        import models  # noqa: PLC0415
        import torch  # noqa: PLC0415
        import train  # noqa: PLC0415

        assert torch.get_num_threads() == 1
        info = datasets.INFO[TEST]
        val = guards.load_part(TEST, "val")
        pool = guards.load_part(TEST, "train")
        assert [s.sid for s in val] == plan["scored_ids"][TEST] and len(pool) == 140
        guards.check_scored(guards.real_split(TEST), val)
        wide = sorted(set(train.THRESHOLDS) | set(EXTRA))
        out: dict = {"addendum_sha256": sha, "thresholds": FINE, "wide_grid": wide, "starts": {}, "pairs": {}, "started_utc": fd_machine.utc(), "torch": torch.__version__}
        kept: dict = {}
        for name, start in plan["starts"][TEST].items():
            t0 = time.time()
            path = Path(start["file"])
            file_sha = hashlib.sha256(path.read_bytes()).hexdigest()
            model = models.build("unet")
            model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
            model = model.to(memory_format=torch.channels_last)
            probs_val = train.predict(model, val)
            probs_train = train.predict(model, pool)
            # reading 1: the threshold of the network's own record
            ref = json.loads(Path(start["record"]).read_text())
            if start["record_kind"] == "tree_check":
                thr1, rows1 = ref["threshold_1"], ref["per_image_1"]
            else:
                thr1, rows1 = ref["threshold"], ref["per_image"]
            by_sid = {r["sid"]: r for r in rows1}
            dice1 = [metrics.dice(p >= thr1, s.target.astype(bool)) for p, s in zip(probs_val, val)]
            worst1 = max(abs(d - by_sid[s.sid]["dice"]) for d, s in zip(dice1, val))
            # reading 2: the threshold from the 140 real training images on the wider grid, by the harness's rule
            grid = train.THRESHOLDS
            train.THRESHOLDS = wide
            try:
                thr2, select2 = train.choose_threshold(probs_train, pool, info)
            finally:
                train.THRESHOLDS = grid
            dice2 = [metrics.dice(p >= thr2, s.target.astype(bool)) for p, s in zip(probs_val, val)]
            # the harness grid on the training images too (is the wider grid needed at all?)
            thr2h, select2h = train.choose_threshold(probs_train, pool, info)
            per_image = []
            for p, s in zip(probs_val, val):
                target = s.target.astype(bool)
                y = target.astype(np.float64).ravel()
                q = np.clip(p.astype(np.float64).ravel(), 1e-7, 1.0 - 1e-7)
                order = np.argsort(-q, kind="stable")
                tp = np.cumsum(y[order])
                precision = tp / np.arange(1, len(y) + 1)
                per_image.append({"sid": s.sid, "dice": [metrics.dice(p >= t, target) for t in FINE],
                                  "soft_dice": float(2.0 * (q * y).sum() / (q.sum() + y.sum())),
                                  "bce": float(-(y * np.log(q) + (1.0 - y) * np.log(1.0 - q)).mean()),
                                  "average_precision": float((precision * y[order]).sum() / max(y.sum(), 1.0)),
                                  "label_fraction": float(y.mean()), "mean_output": float(q.mean())})
            train_curve = [float(np.mean([metrics.dice(p >= t, s.target.astype(bool)) for p, s in zip(probs_train, pool)])) for t in FINE]
            out["starts"][name] = {
                "set": start["set"], "seed": start["seed"], "file_sha256": file_sha, "sha256_is_the_addendums": file_sha == start["sha256"],
                "reading_1": {"threshold": thr1, "dice_per_image": dice1, "dice_mean": float(np.mean(dice1)), "largest_difference_to_its_record": worst1,
                              "threshold_is_the_addendums": thr1 == start["zero_threshold"]},
                "reading_2": {"threshold": thr2, "select_score": select2, "dice_per_image": dice2, "dice_mean": float(np.mean(dice2)),
                              "threshold_on_the_harness_grid": thr2h, "addendum_known_before": plan["known_before"]["zero_label"][name]},
                "per_image": per_image, "mean_dice_of_the_140_training_images_by_threshold": train_curve,
                "wall_s": round(time.time() - t0, 1),
            }
            kept[name] = (probs_val, thr2)
            say(f"{name}: sha ok {file_sha == start['sha256']}; reading 1 at {thr1}: {np.mean(dice1):.4f} (largest difference to its record {worst1:.3g}); "
                f"reading 2 at {thr2}: {np.mean(dice2):.4f}")
        names = list(kept)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                pa, ta = kept[a]
                pb, tb = kept[b]
                out["pairs"][f"{a}|{b}"] = {
                    "mean_abs_difference_of_outputs": float(np.mean([np.abs(x.astype(np.float64) - y.astype(np.float64)).mean() for x, y in zip(pa, pb)])),
                    "dice_between_masks_at_0.5": float(np.mean([metrics.dice(x >= 0.5, y >= 0.5) for x, y in zip(pa, pb)])),
                    "dice_between_masks_at_reading_2_thresholds": float(np.mean([metrics.dice(x >= ta, y >= tb) for x, y in zip(pa, pb)])),
                }
        out["ended_utc"] = fd_machine.utc()
        OUT.parent.mkdir(parents=True, exist_ok=True)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(out))
        tmp.replace(OUT)
        say(f"written {OUT}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
