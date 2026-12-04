"""ONE cell of the second few-label experiment trained again by the checker's own script, in a process of its own.

    python -I -B v_retrain.py --variant rate --test rose1_svc --k 20 --draw 1 --init g1s_units_svc --out FILE

What is the harness's: the network (models.build), the windows and their augmentation (train.batch), the loss
(train.loss_fn), the forward pass (models.forward_padded, train.predict), the loaders behind the first test's guards.
What is the checker's own: the numbers of the cell (v_common.numbers: typed from the addendum, not read from the
builder's plan code), the draw (written again from the protocol's sentence), the TRAINING LOOP (AdamW with weight
decay 1e-4, 5 % linear warm-up, cosine decay to 1 % of the peak rate; typed again below, so that the only two things
that differ between two cells of one draw are seen to be the starting weights and the two numbers steps and rate),
the choice of the threshold on the k images, the Dice of every validation image, and the watch on every file opened.

The result is held against the builder's record of the same cell: threshold, score on the k images, the Dice of every
validation image on both grids, the loss of every step. Beside it, numbers that the record does not hold: the mean
Dice of the validation part at EVERY threshold, threshold-free scores (soft Dice, cross-entropy), the marked share.

Nothing is written but the JSON file --out: no network, no array, no picture.
Exit status: 0 done; 75 the machine or the lock was not free in time; 3 refused by a guard or by the watch; 1 else.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402  (the first test's file with one line changed: where eval/ lies)

os.environ.update(fd_paths.THREAD_ENV)  # one thread, before NumPy or PyTorch is imported
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import fd_machine  # noqa: E402  (the first test's file, unchanged)
import v_common as vc  # noqa: E402

EXIT_BUSY, EXIT_REFUSED = 75, 3


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=sorted(vc.VARIANTS))
    ap.add_argument("--test", required=True, choices=sorted(vc.SPLITS))
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--draw", type=int, required=True)
    ap.add_argument("--init", default="scratch")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--wait", type=float, default=1800.0)
    args = ap.parse_args()
    what = f"checker's retrain {args.variant} {args.test} k{args.k} d{args.draw} {args.init}"
    steps, lr = vc.numbers(args.variant, args.k, args.init)
    seed = 100 + args.draw

    lock = fd_machine.TorchLock(what)
    if not lock.acquire(timeout_s=args.wait, say=say):
        say(f"NOT RUN {what}: the lock of this stage was not free")
        return EXIT_BUSY
    try:
        free, waited = fd_machine.wait_until_free(what, say=say, timeout_s=args.wait)
        if not free:
            say(f"NOT RUN {what}: another process had PyTorch loaded for {waited:.0f} s")
            return EXIT_BUSY
        t_start = time.time()
        started = fd_machine.utc()
        watch = vc.Watch().install()
        import fd_guards as guards  # noqa: PLC0415  (the first test's file, unchanged)

        guards.install()
        import numpy as np  # noqa: PLC0415
        import torch  # noqa: PLC0415
        import datasets  # noqa: PLC0415
        import models  # noqa: PLC0415
        import train  # noqa: PLC0415

        try:
            assert torch.get_num_threads() == 1, torch.get_num_threads()
            plan = vc.plan_block(vc.BUILD / "addendum.md")
            first_plan = vc.plan_block(vc.FIRST / "addendum.md")
            split = vc.SPLITS[args.test]
            assert guards.real_split(args.test) == split, "the guard's split is not the one typed by the checker"
            pool = guards.load_part(args.test, "train")
            scored = guards.load_part(args.test, "val")
            ids = vc.my_draw(args.test, args.k, args.draw)
            assert ids == plan["draw_ids"][args.test][str(args.k)][args.draw] == first_plan["draw_ids"][args.test][str(args.k)][args.draw], "the draw"
            by = {s.sid: s for s in pool}
            chosen = [by[vc.sid_of(args.test, i)] for i in ids]
            who = guards.check_run(split, chosen, scored)
            assert [s.sid for s in scored] == split["val"] and set(who["trained_on"]) <= set(split["train"])

            weights_note = None
            train.set_seed(seed)
            model = models.build("unet")
            if args.init != "scratch":
                wpath = fd_paths.EVAL / "weights" / f"{args.init}__{args.test}__unet__s0.pt"
                sha = hashlib.sha256(wpath.read_bytes()).hexdigest()
                assert sha == plan["weights_sha256"][args.test][args.init] == first_plan["weights_sha256"][args.test][args.init], "the saved network is not the addenda's"
                model.load_state_dict(torch.load(wpath, map_location="cpu", weights_only=True))
                weights_note = {"file": str(wpath), "sha256": sha}
            n_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
            info = replace(datasets.INFO[args.test], crop=64)
            items = train.make_items(chosen)

            # ---- the training loop, typed again ----
            train.set_seed(seed)
            rng = np.random.default_rng(seed)
            model.train().to(memory_format=torch.channels_last)
            opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
            warm = max(1, int(0.05 * steps))

            def factor(step: int) -> float:
                if step < warm:
                    return (step + 1) / warm
                t = (step - warm) / max(1, steps - warm)
                return 0.01 + 0.99 * 0.5 * (1.0 + np.cos(np.pi * t))

            sched = torch.optim.lr_scheduler.LambdaLR(opt, factor)
            losses, rates = [], []
            t0 = time.perf_counter()
            for _ in range(steps):
                x, y, v = train.batch(rng, items, info.crop, info.norm_scope)
                opt.zero_grad(set_to_none=True)
                loss = train.loss_fn(models.forward_padded(model, x), y, v)
                loss.backward()
                rates.append(float(opt.param_groups[0]["lr"]))
                opt.step()
                sched.step()
                losses.append(loss.item())
            train_time = time.perf_counter() - t0

            # ---- threshold and scores, the checker's own ----
            probs_k = train.predict(model, chosen)
            probs_v = train.predict(model, scored)
            thr, fit, fit_curve = vc.choose_threshold(probs_k, chosen, vc.GRID)
            wide = sorted(set(vc.GRID) | set(vc.EXTRA))
            thr_w, fit_w, fit_curve_w = vc.choose_threshold(probs_k, chosen, wide)
            val_rows = [vc.dice(p >= thr, s.target, s.valid) for p, s in zip(probs_v, scored)]
            val_rows_w = [vc.dice(p >= thr_w, s.target, s.valid) for p, s in zip(probs_v, scored)]
            val_curve = [vc.mean_dice_at(probs_v, scored, t) for t in wide]
            per_image_curve = [[vc.dice(p >= t, s.target, s.valid) for t in wide] for p, s in zip(probs_v, scored)]

            def masks(samples):  # noqa: ANN001, ANN202
                return [np.ones(s.image.shape, bool) if s.valid is None else s.valid for s in samples]

            def soft(probs, samples):  # noqa: ANN001, ANN202
                sd, ce, marked, labelled = [], [], [], []
                for p, s, m in zip(probs, samples, masks(samples)):
                    pp = p[m].astype(np.float64)
                    tt = s.target[m].astype(np.float64)
                    sd.append(float(2.0 * (pp * tt).sum() / (pp.sum() + tt.sum())))
                    q = np.clip(pp, 1e-7, 1 - 1e-7)
                    ce.append(float(-(tt * np.log(q) + (1 - tt) * np.log(1 - q)).mean()))
                    marked.append(float((pp >= thr).mean()))
                    labelled.append(float(tt.mean()))
                return {"soft_dice": sd, "cross_entropy": ce, "marked_share_at_the_threshold": marked, "labelled_share": labelled}

            out = {
                "what": what, "variant": args.variant, "test": args.test, "k": args.k, "draw": args.draw, "init": args.init,
                "steps": steps, "lr": lr, "seed": seed, "threads": torch.get_num_threads(), "parameters": n_params, "weights": weights_note,
                "trained_on": who["trained_on"], "scored_ids": who["scored_ids"],
                "threshold": thr, "fit_on_the_k_images": fit, "threshold_wider_grid": thr_w, "fit_wider_grid": fit_w,
                "val_dice_per_image": val_rows, "val_dice_mean": float(np.mean(val_rows)),
                "val_dice_per_image_wider_grid": val_rows_w, "val_dice_mean_wider_grid": float(np.mean(val_rows_w)),
                "loss_first20": float(np.mean(losses[:20])), "loss_last50": float(np.mean(losses[-50:])), "losses": [round(v_, 6) for v_ in losses],
                "rate_first": rates[0], "rate_peak": max(rates), "rate_last": rates[-1], "rate_sum": float(np.sum(rates)),
                "share_of_the_summed_rate_in_the_last_fifth": float(np.sum(rates[-(steps // 5):]) / np.sum(rates)),
                "thresholds": wide, "fit_dice_at_every_threshold": fit_curve_w, "val_dice_at_every_threshold": val_curve,
                "val_dice_per_image_at_every_threshold": per_image_curve,
                "val_threshold_free": soft(probs_v, scored), "fit_threshold_free": {k_: float(np.mean(v_)) for k_, v_ in soft(probs_k, chosen).items()},
                "train_time_s": round(train_time, 1), "started_utc": started, "watch": watch.census(),
            }
        except guards.GuardError as exc:
            say(f"REFUSED BY THE GUARD {what}: {exc}")
            return EXIT_REFUSED
        except vc.WatchRefusal as exc:
            say(f"REFUSED BY THE WATCH {what}: {exc}")
            return EXIT_REFUSED

        # ---- held against the builder's record, and for a cell with the first test's constants against the first test's record ----
        name = f"fewrate__{args.variant}__{args.test}__unet__k{args.k}__d{args.draw}__{args.init}"

        def against(rec_path: Path, with_step_losses: bool) -> dict:
            c: dict = {"record": str(rec_path), "exists": rec_path.exists()}
            if not rec_path.exists():
                return c
            rec = json.loads(rec_path.read_text())
            theirs = [r["dice"] for r in rec["per_image"]]
            theirs_w = [r["dice"] for r in rec["wider_grid"]["per_image"]]
            c.update(
                same_numbers_of_the_cell=bool(rec["steps"] == steps and rec["lr"] == lr and rec["seed"] == seed and rec["threads"] == 1 and rec["crop"] == 64 and rec["batch"] == 4
                                              and rec["n_train"] == args.k and rec["parameters"] == n_params),
                same_images=bool(rec["trained_on"] == who["trained_on"] and rec["scored_ids"] == who["scored_ids"] and [r["sid"] for r in rec["per_image"]] == who["scored_ids"]),
                threshold=[rec["threshold"], thr], threshold_wider=[rec["wider_grid"]["threshold"], thr_w],
                fit=[rec["select_score"], fit], fit_wider=[rec["wider_grid"]["select_score"], fit_w],
                val_mean=[float(np.mean(theirs)), float(np.mean(val_rows))],
                largest_difference_of_an_image=float(max(abs(a - b) for a, b in zip(theirs, val_rows))),
                largest_difference_of_an_image_wider_grid=float(max(abs(a - b) for a, b in zip(theirs_w, val_rows_w))),
                loss_first=[rec["loss_first"], out["loss_first20"]], loss_last=[rec["loss_last"], out["loss_last50"]],
                marked_share=[float(np.mean([r["pred_fraction"] for r in rec["per_image"]])), float(np.mean(out["val_threshold_free"]["marked_share_at_the_threshold"]))],
            )
            same = bool(c["same_numbers_of_the_cell"] and c["same_images"] and rec["threshold"] == thr and rec["wider_grid"]["threshold"] == thr_w
                        and rec["select_score"] == fit and c["largest_difference_of_an_image"] == 0.0 and c["largest_difference_of_an_image_wider_grid"] == 0.0
                        and rec["loss_first"] == out["loss_first20"] and rec["loss_last"] == out["loss_last50"])
            if with_step_losses:
                c["losses_n"] = [len(rec["losses"]), len(losses)]
                c["largest_difference_of_a_step_loss"] = float(max(abs(a - b) for a, b in zip(rec["losses"], out["losses"]))) if len(rec["losses"]) == len(losses) else None
                same = same and c["largest_difference_of_a_step_loss"] == 0.0
            c["identical"] = same
            return c

        cmp = against(vc.BUILD / "runs" / f"{name}.json", True)
        first_cmp = None
        if args.variant == "base":  # the first test's constants: its record of the same cell (it holds no loss of every step)
            first_cmp = against(vc.FIRST / "runs" / f"fewdev__{args.test}__unet__k{args.k}__d{args.draw}__{args.init}.json", False)
            out["against_the_first_tests_record"] = first_cmp
        verdicts = [c["identical"] for c in (cmp, first_cmp) if c is not None and c.get("exists")]
        out["identical"] = bool(verdicts) and all(verdicts)
        cmp = dict(cmp) if cmp.get("exists") else dict(first_cmp or cmp)
        cmp["identical"] = out["identical"]
        out["against_the_record"] = cmp
        out.update(ended_utc=fd_machine.utc(), wall_s=round(time.time() - t_start, 1), waited_s=round(waited, 1), nice=os.nice(0), load_average=os.getloadavg()[0])
        args.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(out, indent=1))
        tmp.replace(args.out)
        say(f"{name}: Dice {out['val_dice_mean']:.6f} (record {cmp.get('val_mean', [None])[0]}); threshold {thr}; fit {fit:.6f}; steps {steps} lr {lr:g}; "
            f"train {train_time:.0f} s; IDENTICAL TO THE RECORD: {cmp.get('identical')}; watch {watch.census()['distinct_files']}, refused {len(watch.refused)}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
