"""ONE cell of the third few-label experiment trained again by the checker's own loop, and held against its record.

    python -I -B v_retrain.py --variant fast|slow --test TEST --k K --draw D --init scratch|START --out FILE

The harness's: the network (models.build), the windows and the augmentation (train.make_items, train.batch), the loss
(train.loss_fn), the forward pass (models.forward_padded, train.predict), the guarded loader of the first test
(fd_guards.py, byte copy). The checker's own, written from the texts: the draw, the steps and the rate of the cell
(nothing of the colleague's plan module is imported: the cell gets the saved network, the steps and the rate and
nothing else of a variant), the training loop (AdamW, weight decay 1e-4, 5 % warm-up, cosine to 1 %), the choice of the
threshold on the k images (tie 0.002, nearest 0.5, the higher on a draw), the Dice.

Beside the comparison with the record it keeps, as NUMBERS ONLY, what the attempts to break the reading need: the
validation Dice at every threshold of the wider grid (the best of them uses validation labels and is a diagnostic,
never a reading), the soft Dice and the cross-entropy of the outputs (no threshold), the marked share.
Nothing is written but the JSON file of numbers; the network is never saved.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

sys.path.insert(0, str(vc.THEIRS))
import fd_paths  # noqa: E402  (the colleague's file, byte copy: puts the harness on the path; EVAL resolves to eval/ from verify/ as from build/)

os.environ.update(fd_paths.THREAD_ENV)
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
import fd_machine  # noqa: E402  (the first test's file, byte copy)


def say(msg: str) -> None:
    print(f"{vc.utc()} {msg}", flush=True)


def my_dice(pred, target) -> float:  # noqa: ANN001
    import numpy as np

    a, b, both = int(np.count_nonzero(pred)), int(np.count_nonzero(target)), int(np.count_nonzero(pred & target))
    return 1.0 if a + b == 0 else 2.0 * both / (a + b)


def dice_at(probs: list, samples: list, thr: float) -> list[float]:
    out = []
    for p, s in zip(probs, samples):
        pred = p >= thr
        target = s.target.astype(bool)
        if s.valid is not None:
            pred, target = pred & s.valid, target & s.valid
        out.append(my_dice(pred, target))
    return out


def my_threshold(probs: list, samples: list, grid: list[float]) -> tuple[float, float]:
    scores = [(sum(dice_at(probs, samples, t)) / len(samples), t) for t in grid]
    top = max(s for s, _ in scores)
    near = [(abs(t - 0.5), -t, t, s) for s, t in scores if s >= top - vc.TIE]
    _, _, thr, score = min(near)
    return thr, score


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=("fast", "slow"))
    ap.add_argument("--test", required=True, choices=vc.TESTS)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--draw", type=int, required=True)
    ap.add_argument("--init", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--wait", type=float, default=1800.0)
    args = ap.parse_args()
    what = f"own {args.variant} {args.test} k{args.k} d{args.draw} {args.init}"
    lock = fd_machine.TorchLock(what)  # verify/logs/pytorch.lock: no two processes of the check have PyTorch loaded together
    if not lock.acquire(timeout_s=args.wait, say=say):
        return 75
    try:
        free, waited = fd_machine.wait_until_free(what, say=say, timeout_s=args.wait)
        if not free:
            return 75
        watch = vc.Watch().install()
        import fd_guards  # noqa: PLC0415  the first test's guards, unchanged

        fd_guards.install()
        import dataclasses  # noqa: PLC0415
        import random  # noqa: PLC0415

        import datasets  # noqa: PLC0415
        import models  # noqa: PLC0415
        import numpy as np  # noqa: PLC0415
        import torch  # noqa: PLC0415
        import train  # noqa: PLC0415

        t_all = time.time()
        test, k, draw, init = args.test, args.k, args.draw, args.init
        steps, lr, seed = vc.STEPS[k], vc.RATE[args.variant], 100 + draw
        assert torch.get_num_threads() == 1, torch.get_num_threads()
        info = dataclasses.replace(datasets.INFO[test], crop=64)
        pool = fd_guards.load_part(test, "train")
        val = fd_guards.load_part(test, "val")
        ids = vc.my_draw(test, k, draw)
        by = {s.sid.split("_")[-1]: s for s in pool}
        chosen = [by[i] for i in ids]
        assert [s.sid for s in val] == vc.SPLIT[test]["val"], "the scored images are not the validation part as the checker typed it"
        assert all(s.sid in vc.SPLIT[test]["train"] for s in chosen) and not {s.sid for s in chosen} & {s.sid for s in val}
        assert not {s.group for s in chosen} & {s.group for s in val}

        weights = None
        weights_sha = None
        if init != "scratch":
            weights = vc.weights_file(test, init)
            weights_sha = vc.sha256(weights)
            plan = vc.plan_of(vc.BUILD / "addendum.md")
            assert weights_sha == plan["starts"][test][init]["sha256"], "the saved network is not the file the addendum names"

        def seed_all() -> None:
            random.seed(seed)
            np.random.seed(seed % (2**32))
            torch.manual_seed(seed)

        seed_all()
        model = models.build("unet")
        if weights is not None:
            model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        n_par = sum(p.numel() for p in model.parameters() if p.requires_grad)
        items = train.make_items(chosen)

        # ---- the checker's loop
        seed_all()
        rng = np.random.default_rng(seed)
        model.train().to(memory_format=torch.channels_last)
        opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
        warm = max(1, int(0.05 * steps))

        def factor(step: int) -> float:
            if step < warm:
                return (step + 1) / warm
            t = (step - warm) / max(1, steps - warm)
            return 0.01 + 0.99 * 0.5 * (1.0 + np.cos(np.pi * t))

        losses, rates = [], []
        t0 = time.perf_counter()
        for step in range(steps):
            for g in opt.param_groups:
                g["lr"] = lr * factor(step)
            rates.append(float(lr * factor(step)))
            x, y, v = train.batch(rng, items, info.crop, info.norm_scope)
            opt.zero_grad(set_to_none=True)
            loss = train.loss_fn(models.forward_padded(model, x), y, v)
            loss.backward()
            opt.step()
            losses.append(float(loss.item()))
        train_time = time.perf_counter() - t0

        p_sel = train.predict(model, chosen)
        p_val = train.predict(model, val)
        thr, sel = my_threshold(p_sel, chosen, vc.GRID)
        thr_w, sel_w = my_threshold(p_sel, chosen, vc.WIDE)
        rows = dice_at(p_val, val, thr)
        rows_w = dice_at(p_val, val, thr_w)

        # ---- diagnostics, numbers only
        by_thr = {str(t): float(np.mean(dice_at(p_val, val, t))) for t in vc.WIDE}
        fit_by_thr = {str(t): float(np.mean(dice_at(p_sel, chosen, t))) for t in vc.WIDE}
        best_t = max(vc.WIDE, key=lambda t: by_thr[str(t)])
        soft, bce, marked, labelled, top = [], [], [], [], []
        for p, s in zip(p_val, val):
            m = np.ones(p.shape, bool) if s.valid is None else s.valid
            pp, tt = p[m].astype(np.float64), s.target[m].astype(np.float64)
            soft.append(float(2.0 * (pp * tt).sum() / (pp.sum() + tt.sum())))
            eps = 1e-7
            bce.append(float(-(tt * np.log(np.clip(pp, eps, 1)) + (1 - tt) * np.log(np.clip(1 - pp, eps, 1))).mean()))
            marked.append(float((pp >= thr).mean()))
            labelled.append(float(tt.mean()))
            top.append(float(pp.max()))
        result = {
            "cell": {"variant": args.variant, "test": test, "k": k, "draw": draw, "init": init}, "by": "the checker's own loop",
            "steps": steps, "lr": lr, "seed": seed, "parameters": n_par, "trained_on": [s.sid for s in chosen], "scored_ids": [s.sid for s in val],
            "weights": None if weights is None else {"file": str(weights), "sha256": weights_sha},
            "first_rate": rates[0], "last_rate": rates[-1], "summed_rate_over_peak_times_steps": float(sum(rates) / (lr * steps)),
            "threshold": thr, "select_score": sel, "threshold_wide": thr_w, "select_score_wide": sel_w,
            "dice": float(np.mean(rows)), "dice_wide": float(np.mean(rows_w)), "per_image": rows, "per_image_wide": rows_w,
            "loss_first": float(np.mean(losses[:20])), "loss_last": float(np.mean(losses[-50:])), "losses": [round(x, 6) for x in losses],
            "diagnostics": {"validation_dice_by_threshold": by_thr, "fit_by_threshold": fit_by_thr, "best_threshold_on_validation_DIAGNOSTIC_ONLY": best_t,
                            "dice_at_that_threshold": by_thr[str(best_t)], "dice_at_0.5": by_thr["0.5"], "soft_dice": float(np.mean(soft)),
                            "cross_entropy": float(np.mean(bce)), "marked_share": float(np.mean(marked)), "labelled_share": float(np.mean(labelled)),
                            "highest_output": float(max(top))},
            "train_time_s": train_time, "wall_s": round(time.time() - t_all, 1), "watch": watch.counts(), "written_utc": vc.utc(),
        }

        # ---- against the record
        name = f"fewequal__{args.variant}__{test}__unet__k{k}__d{draw}__{init}"
        rec_path = vc.RUNS / f"{name}.json"
        if rec_path.exists():
            rec = json.loads(rec_path.read_text())
            r_rows = [r["dice"] for r in rec["per_image"]]
            r_rows_w = [r["dice"] for r in rec["wider_grid"]["per_image"]]
            diffs = {
                "threshold": [rec["threshold"], thr], "threshold_wide": [rec["wider_grid"]["threshold"], thr_w],
                "select_score": abs(rec["select_score"] - sel), "select_score_wide": abs(rec["wider_grid"]["select_score"] - sel_w),
                "largest_difference_of_an_image": max(abs(a - b) for a, b in zip(r_rows, rows)),
                "largest_difference_of_an_image_wide": max(abs(a - b) for a, b in zip(r_rows_w, rows_w)),
                "loss_first": abs(rec["loss_first"] - result["loss_first"]), "loss_last": abs(rec["loss_last"] - result["loss_last"]),
                "step_losses_that_differ": sum(a != b for a, b in zip(rec["losses"], result["losses"])), "steps_compared": len(rec["losses"]),
                "dice_in_the_record": float(np.mean(r_rows)), "dice_now": result["dice"],
                "steps_lr_seed_in_the_record": [rec["steps"], rec["lr"], rec["seed"]], "trained_on_in_the_record": rec["trained_on"],
                "weights_sha_in_the_record": (rec.get("init_weights") or {}).get("sha256"),
                "marked_share_in_the_record": float(np.mean([r["pred_fraction"] for r in rec["per_image"]])),
            }
            # (15:07 UTC, 4 December: the score on the k images is MY mean of k Dice values, summed in order; the harness's is numpy's mean. For k = 20 the two can differ in
            # the last binary digit (2.2e-16 in the first such cell). So this one comparison is to 1e-12; every per-image Dice, both thresholds, both losses and
            # every step's loss are still compared exactly. The strict flag is kept beside it.)
            diffs["identical_also_in_the_last_digit_of_the_mean_on_the_k_images"] = diffs["select_score"] == 0.0 and diffs["select_score_wide"] == 0.0
            identical = (rec["threshold"] == thr and rec["wider_grid"]["threshold"] == thr_w and diffs["select_score"] <= 1e-12 and diffs["select_score_wide"] <= 1e-12
                         and diffs["largest_difference_of_an_image"] == 0.0 and diffs["largest_difference_of_an_image_wide"] == 0.0 and diffs["loss_first"] == 0.0
                         and diffs["loss_last"] == 0.0 and diffs["step_losses_that_differ"] == 0 and len(rec["losses"]) == len(losses)
                         and [rec["steps"], rec["lr"], rec["seed"]] == [steps, lr, seed] and rec["trained_on"] == [s.sid for s in chosen]
                         and rec["scored_ids"] == [s.sid for s in val] and diffs["weights_sha_in_the_record"] == weights_sha)
            result["against_the_record"] = {"record": name, "identical": bool(identical), **diffs}
        else:
            result["against_the_record"] = {"record": name, "identical": None, "note": "no such record"}
        args.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=1))
        tmp.replace(args.out)
        a = result["against_the_record"]
        say(f"{what}: Dice {result['dice']:.6f} (record {a.get('dice_in_the_record')}), thr {thr}/{thr_w}, identical to the record: {a['identical']}; "
            f"opened below the real sets: {result['watch']}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
