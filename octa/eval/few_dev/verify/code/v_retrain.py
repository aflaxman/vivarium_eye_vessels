"""Independent check: ONE cell of the plan trained again, by a script of my own, and held against its record.

    python -I -B v_retrain.py TEST K DRAW INIT

What is the harness's: the network (models.build), the training loop (train.fit, seeded) and the forward pass
(train.predict). What is mine: which images are drawn (v_common.my_draw, from the protocol's CRC-32 rule), the order of
the calls (written from train.run_and_score as I read it, not through few_dev/code), the choice of the threshold on
the k images and every score (v_score.py). Nothing of few_dev/code is imported.

The process takes the queue's lock before PyTorch is imported, waits while another process has PyTorch loaded, runs
with one thread, and carries a watch that refuses to open anything but a training or validation file. No weight
is written; numbers only go to verify/out/retrain__<cell>.json.
"""
from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402
import v_machine as m  # noqa: E402

test, k, draw, init = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
assert test in c.TESTS and k in c.KS and draw in c.DRAWS and init in c.INITS[test]
what = f"training again {test} k{k} d{draw} {init}"
os.environ.update(m.THREAD_ENV)
watch = m.Watch(refuse=True)
held = m.lock(what)
try:
    waited = m.wait_free(what)
    t_start = time.time()
    sys.path.insert(0, str(c.EVAL / "code"))
    import numpy as np  # noqa: E402
    import torch  # noqa: E402
    import datasets  # noqa: E402
    import models  # noqa: E402
    import train  # noqa: E402
    import v_score as vs  # noqa: E402

    assert torch.get_num_threads() == 1
    rec = json.loads((c.RUNS / f"{c.record_name(test, k, draw, init)}.json").read_text())
    prim = c.PRIMARY[test]
    info = replace(datasets.INFO[test], crop=64)
    pool = datasets.load(test, "train")
    val = datasets.load(test, "val")
    assert [s.sid for s in pool] == c.sids(test, "train") and [s.sid for s in val] == c.sids(test, "val")
    ids = c.my_draw(test, k, draw)
    by = {s.sid.split("_")[-1]: s for s in pool}
    chosen = [by[i] for i in ids]
    assert not {s.sid for s in chosen} & {s.sid for s in val}
    seed, steps = 100 + draw, c.STEPS[k]
    lr = 0.002 if init == "scratch" else 0.0003
    # the order of train.run_and_score: seed, build, (load), items, fit
    train.set_seed(seed)
    model = models.build("unet")
    if init != "scratch":
        model.load_state_dict(torch.load(c.EVAL / "weights" / f"{init}__{test}__unet__s0.pt", map_location="cpu", weights_only=True))
    items = train.make_items(chosen)
    fitted = train.fit(model, items, steps, info.crop, info.norm_scope, lr, seed)
    t0 = time.time()
    probs_k = train.predict(model, chosen)
    probs_v = train.predict(model, val)
    thr, select_score, on_k = vs.choose(test, probs_k, chosen, vs.GRID)
    thr_w, select_w, _ = vs.choose(test, probs_k, chosen, vs.WIDE)
    mine = [vs.primary(test, p, thr, s) for p, s in zip(probs_v, val)]
    mine_w = [vs.primary(test, p, thr_w, s) for p, s in zip(probs_v, val)]
    # what the VALIDATION images would have chosen, had they been asked (they were not): for the question of the threshold
    thr_val, val_best, on_val = vs.choose(test, probs_v, val, vs.GRID)
    top = float(max(p.max() for p in probs_v))
    theirs = [r[prim] for r in rec["per_image"]]
    theirs_w = [r[prim] for r in rec["wider_grid"]["per_image"]]
    out = {
        "cell": {"test": test, "k": k, "draw": draw, "init": init}, "written_utc": m.utc(), "images_drawn": ids, "images_of_the_record": rec["train_ids"],
        "steps": steps, "lr": lr, "seed": seed, "threads": torch.get_num_threads(), "nice": os.nice(0),
        "waited_for_a_free_machine_s": round(waited, 1), "train_time_s": round(fitted["train_time_s"], 1), "scoring_s": round(time.time() - t0, 1),
        "seconds_with_pytorch": round(time.time() - t_start, 1),
        "loss_first": [fitted["loss_first"], rec["loss_first"]], "loss_last": [fitted["loss_last"], rec["loss_last"]],
        "threshold_mine_from_the_k_images": thr, "threshold_of_the_record": rec["threshold"],
        "score_on_the_k_images_mine": select_score, "score_on_the_k_images_record": rec["select_score"],
        "wider_grid_threshold_mine": thr_w, "wider_grid_threshold_record": rec["wider_grid"]["threshold"],
        "score_mine": float(np.mean(mine)), "score_record": float(np.mean(theirs)),
        "largest_difference_of_an_image": float(max(abs(a - b) for a, b in zip(mine, theirs))),
        "wider_grid_score_mine": float(np.mean(mine_w)), "wider_grid_score_record": float(np.mean(theirs_w)),
        "wider_grid_largest_difference_of_an_image": float(max(abs(a - b) for a, b in zip(mine_w, theirs_w))),
        "highest_output_mine": top, "highest_output_record": rec["output_check"]["highest_output"],
        "threshold_the_validation_images_would_have_chosen": thr_val, "their_score_at_it": val_best,
        "validation_score_by_threshold": {str(t): round(v, 6) for t, v in on_val.items()},
        "k_image_score_by_threshold": {str(t): round(v, 6) for t, v in on_k.items()},
        "watch": watch.report(), "weights_written": False,
    }
    name = f"retrain__{test}__k{k}__d{draw}__{init}.json"
    (c.OUT / name).write_text(json.dumps(out, indent=1))
    print(f"{m.utc()} {what}: score mine {out['score_mine']:.6f}, record {out['score_record']:.6f}, largest difference of an image {out['largest_difference_of_an_image']:.2e}; "
          f"threshold from the k images {thr} (record {rec['threshold']}); the validation images would have chosen {thr_val} ({val_best:.4f}); wider grid {thr_w} "
          f"(record {rec['wider_grid']['threshold']}), difference {out['wider_grid_largest_difference_of_an_image']:.2e}; losses {fitted['loss_first']:.6f}/{fitted['loss_last']:.6f} "
          f"(record {rec['loss_first']:.6f}/{rec['loss_last']:.6f}); highest output {top:.6f} (record {rec['output_check']['highest_output']:.6f}); "
          f"train {fitted['train_time_s']:.0f} s, waited {waited:.0f} s; opened {watch.report()['opened']}", flush=True)
finally:
    m.unlock(held)
