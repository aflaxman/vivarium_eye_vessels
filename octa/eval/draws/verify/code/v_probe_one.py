"""ONE cell of the experiment on draws trained again by the checker, with the scores of the validation images at
EVERY threshold kept beside the record (a description of the checker's, no reading).

    python -I -B v_probe_one.py --variant fast|slow --k K --draw D --init START

The cell is run by the builder's function fd_core.few_labels_draws() from byte-for-byte copies of the builder's six
modules (fd_core, fd_guards, fd_plan, fd_paths, fd_machine, fd_run_one) under a byte-for-byte copy of the addendum,
in the root eval/draws/verify: the record it writes (verify/runs/<name>.json) is what that code gives and is held
against the builder's record of the same cell afterwards. The process follows fd_run_one.py step for step (one thread,
the lock, the wait for a machine without another PyTorch process, the guards before PyTorch).

The one addition: fd_core.wider_grid() is called by few_labels_draws() with the outputs of the trained network on the
k training images and on the ten validation images. It is wrapped here by a function that first returns what the
builder's function returns (the record is untouched) and then, from the same outputs in memory, takes the Dice of
every validation image and of every trained image at every threshold of a fine grid, and three numbers without a
threshold. They go to verify/probe/<name>.json. No network and no output of a network is written; nothing of a test
part is touched (the guards are the builder's, installed before any picture is read).
"""
from __future__ import annotations

import argparse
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

EXIT_BUSY, EXIT_REFUSED = 75, 3
FINE = [round(0.01 * i, 2) for i in range(1, 100)]
PROBE_DIR = fd_paths.REAL_ROOT / "probe"


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def curves(probs: list, samples: list) -> dict:
    """Dice of every picture at every threshold of the fine grid (the harness's metrics.dice on p >= t, as its
    choose_threshold() and its score() take it for a mask label without a validity mask), and numbers without a
    threshold: soft Dice, mean cross-entropy, and the area under the precision-recall curve (average precision)."""
    import metrics  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    rows = []
    for p, s in zip(probs, samples):
        assert s.valid is None, "this probe is written for a label without a validity mask (OCTA-500)"
        target = s.target.astype(bool)
        dice = [metrics.dice(p >= t, target) for t in FINE]
        y = target.astype(np.float64).ravel()
        q = np.clip(p.astype(np.float64).ravel(), 1e-7, 1.0 - 1e-7)
        soft = float(2.0 * (q * y).sum() / (q.sum() + y.sum()))
        bce = float(-(y * np.log(q) + (1.0 - y) * np.log(1.0 - q)).mean())
        order = np.argsort(-q, kind="stable")
        tp = np.cumsum(y[order])
        precision = tp / np.arange(1, len(y) + 1)
        ap = float((precision * y[order]).sum() / max(y.sum(), 1.0))
        rows.append({"sid": s.sid, "dice": dice, "soft_dice": soft, "bce": bce, "average_precision": ap, "label_fraction": float(y.mean()),
                     "mean_output": float(q.mean())})
    return {"thresholds": FINE, "per_image": rows}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--draw", type=int, required=True)
    ap.add_argument("--init", required=True)
    ap.add_argument("--test", default="octa500_3m")
    ap.add_argument("--wait", type=float, default=1800.0)
    args = ap.parse_args()
    import fd_plan  # noqa: PLC0415

    fd_plan.load()
    what = f"probe {args.variant} {args.test} k{args.k} d{args.draw} {args.init}"
    lock = fd_machine.TorchLock(what)
    if not lock.acquire(timeout_s=args.wait, say=say):
        say(f"NOT RUN {what}: the lock of this stage was not free within {args.wait:.0f} s")
        return EXIT_BUSY
    try:
        free, waited = fd_machine.wait_until_free(what, say=say, timeout_s=args.wait)
        if not free:
            say(f"NOT RUN {what}: another process had PyTorch loaded for {waited:.0f} s")
            return EXIT_BUSY
        import fd_guards  # noqa: PLC0415

        try:
            import fd_core  # noqa: PLC0415

            name = fd_plan.record_name({"kind": "few", "variant": args.variant, "test": args.test, "k": args.k, "draw": args.draw, "init": args.init})
            if fd_core.have(name):
                say(f"NOT RUN {what}: the record {name} is there already (a probe is taken in the process that trains)")
                return 1
            box: dict = {}
            original = fd_core.wider_grid

            def watched(select_probs, select, scored_probs, scored, info):  # noqa: ANN001, ANN202
                out = original(select_probs, select, scored_probs, scored, info)
                box["scored"] = curves(scored_probs, scored)
                box["select"] = curves(select_probs, select)
                box["calls"] = box.get("calls", 0) + 1
                return out

            fd_core.wider_grid = watched
            try:
                rec = fd_core.few_labels_draws(args.variant, args.test, args.k, args.draw, args.init)
            finally:
                fd_core.wider_grid = original
        except fd_guards.GuardError as exc:
            say(f"REFUSED {what}: {exc}")
            return EXIT_REFUSED
        assert box.get("calls") == 1, "the watched function was not called exactly once"
        assert [r["sid"] for r in box["scored"]["per_image"]] == rec["scored_ids"] and [r["sid"] for r in box["select"]["per_image"]] == rec["trained_on"]
        # the curve must hold the record's own score: the Dice of every validation image at the record's threshold
        i = FINE.index(rec["threshold"])
        worst = max(abs(row["dice"][i] - old["dice"]) for row, old in zip(box["scored"]["per_image"], rec["per_image"]))
        assert worst == 0.0, f"the curve does not hold the record's own scores at its threshold (largest difference {worst})"
        PROBE_DIR.mkdir(parents=True, exist_ok=True)
        out = {"name": name, "variant": args.variant, "k": args.k, "draw": args.draw, "init": args.init, "record_threshold": rec["threshold"],
               "record_dice_mean": rec["summary"]["dice"]["mean"], "largest_difference_to_the_record_at_its_threshold": worst,
               "scored": box["scored"], "select": box["select"], "written_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())}
        tmp = PROBE_DIR / f"{name}.tmp"
        tmp.write_text(json.dumps(out))
        tmp.replace(PROBE_DIR / f"{name}.json")
        s, p = rec["summary"], rec["primary"]
        say(f"{rec['name']}: {p} {s[p]['mean']:.4f} over {rec['n_test']} validation images; thr {rec['threshold']} steps {rec['steps']} lr {rec['lr']:g}; "
            f"probe written; addendum {rec['addendum_sha256'][:12]}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
