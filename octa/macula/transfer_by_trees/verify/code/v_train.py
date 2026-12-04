"""ONE training of a simulated set by direct calls of the harness, scored on the real VALIDATION part in the two readings
of the addendum. Loads PyTorch: run it through v_queue.py only.

    octa/eval/venv/bin/python -I -B verify/code/v_train.py SET_FOLDER TEST SEED NAME [--against RECORD.json]

What the harness's run_and_score does for a simulated set, call for call (train.set_seed(seed); models.build("unet");
train.make_items(training pictures); train.fit(model, items, 2000, window, norm scope, 0.002, seed)), with nothing of
the builder's code and nothing of the few-label stage but its guards (fd_guards.install(): no test part can be loaded in
this process). The first 87 pictures of the set train, the last 9 give the threshold of reading 1 (simset.load).
Scoring is v_score.py's (my own threshold choice, the harness's metrics).

With --against RECORD.json (a record of the builder's of the same set, test and seed): the trained network is held
against the saved network of that record, tensor by tensor, and the scores against the record's, image by image.

Writes verify/work/trainings/NAME.json (numbers only) and NAME.pt (the network: trained on simulated pictures only).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_score as vs  # noqa: E402  (sets one thread, installs the guards, imports the harness)

np, torch, train, models, simset, datasets, guards = vs.np, vs.torch, vs.train, vs.models, vs.simset, vs.datasets, vs.guards
STEPS, LR = 2000, 0.002


def main() -> int:
    folder, test, seed, name = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3]), sys.argv[4]
    against = Path(sys.argv[sys.argv.index("--against") + 1]) if "--against" in sys.argv else None
    out_dir = vs.OUT / "trainings"
    out_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    assert test in vs.SET and torch.get_num_threads() == 1 and train.BATCH == 4
    info = datasets.INFO[test]
    mask_kind, deep = info.label_kind == "mask", test == "rose1_dvc"
    assert info.crop == (88 if test == "giarratano" else 96)
    sim_val, warnings = simset.load(folder, info, "val")
    sim_train, _ = simset.load(folder, info, "train")
    assert not warnings, warnings
    real_val, real_train = guards.load_part(test, "val"), guards.load_part(test, "train")
    assert [s.sid for s in real_val] == vs.VAL[test] and [s.sid for s in real_train] == vs.TRAIN[test]
    fingerprint = simset.fingerprint(folder, info.policy)
    # ---- the training, as train.run_and_score does it
    train.set_seed(seed)
    model = models.build("unet")
    items = train.make_items(sim_train)
    fitted = train.fit(model, items, STEPS, info.crop, info.norm_scope, LR, seed)
    weights = out_dir / f"{name}.pt"
    torch.save(model.state_dict(), weights)
    # ---- the two readings
    key = "dice" if mask_kind else "cl_f1"
    probs_sim = train.predict(model, sim_val)
    thr1, select1 = vs.choose(vs.curve(probs_sim, sim_val, mask_kind, vs.GRID), vs.GRID)
    probs_val, probs_train = train.predict(model, real_val), train.predict(model, real_train)
    rows1 = vs.rows_at(probs_val, real_val, thr1, deep)
    thr2, select2 = vs.choose(vs.curve(probs_train, real_train, mask_kind, vs.WIDE), vs.WIDE)
    rows2 = vs.rows_at(probs_val, real_val, thr2, deep)
    valid_of = lambda s: np.ones(s.image.shape, bool) if s.valid is None else s.valid  # noqa: E731
    top = max(float(p[valid_of(s)].max()) for p, s in zip(probs_val, real_val))
    share_top = float(np.mean([(p[valid_of(s)] >= top - 1e-6).mean() for p, s in zip(probs_val, real_val)]))
    record = {
        "name": name, "set_folder": str(folder), "test": test, "seed": seed, "steps": STEPS, "lr": LR, "batch": train.BATCH, "crop": info.crop, "threads": torch.get_num_threads(),
        "n_train": len(sim_train), "n_select": len(sim_val), "first_and_last_training_picture": [sim_train[0].sid, sim_train[-1].sid], "threshold_pictures": [s.sid for s in sim_val],
        "sim_fingerprint": fingerprint, "sim_label_fraction": float(sum(s.target.mean() for s in sim_train) / len(sim_train)),
        "loss_first": fitted["loss_first"], "loss_last": fitted["loss_last"], "train_time_s": fitted["train_time_s"], "primary": key,
        "scored_ids": [s.sid for s in real_val], "threshold_1": thr1, "select_score_1": select1, "threshold_2": thr2, "select_score_2": select2,
        "primary_1": float(np.mean([r[key] for r in rows1])), "primary_2": float(np.mean([r[key] for r in rows2])),
        "per_image_1": rows1, "per_image_2": rows2, "highest_output": top, "share_of_pixels_at_the_highest_output": share_top, "ceiling": bool(share_top > 0.001 and top < 0.999999),
        "weights": {"file": str(weights), "sha256": hashlib.sha256(weights.read_bytes()).hexdigest(), "trained_on": "simulated pictures only"},
        "torch": torch.__version__, "wall_s": round(time.time() - t_start, 1), "started_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t_start)),
    }
    # the regions about the fovea, as v_score.py takes them (added 10:27, before any training of the null sets)
    if test in ("octa500_3m", "rose1_svc", "rose1_dvc"):
        centres = {s.sid: {"middle": ((s.image.shape[0] - 1) / 2.0, (s.image.shape[1] - 1) / 2.0), "darkest": vs.fovea_estimate(s.image, s.valid)} for s in real_val}
        ring: dict = {}
        for which in ("middle", "darkest"):
            for reading, thr in (("reading_1", thr1), ("reading_2", thr2)):
                per_region: dict = {}
                for p, s in zip(probs_val, real_val):
                    for region_name, region in vs.regions(s.image.shape, centres[s.sid][which]).items():
                        per_region.setdefault(region_name, []).append(vs.restricted(p >= thr, s, region, mask_kind)["score"])
                ring[f"{which}__{reading}"] = {k: (float(np.mean([x for x in v if x is not None])) if any(x is not None for x in v) else None) for k, v in per_region.items()}
        record["regions"] = ring
    grid_curve = vs.curve(probs_val, real_val, mask_kind, vs.WIDE)
    record["best_on_validation"] = {"threshold": vs.WIDE[int(np.argmax(grid_curve))], "score": float(max(grid_curve))}
    if against is not None:
        theirs = json.loads(against.read_text())
        assert theirs["test_set"] == test and theirs["seed"] == seed and Path(theirs["sim_folder"]).resolve() == folder, "the record is not of this set, test and seed"
        saved = torch.load(theirs["weights"]["file"], map_location="cpu", weights_only=True)
        mine = model.state_dict()
        same_keys = list(saved) == list(mine)
        worst = max(float((saved[k].float() - mine[k].float()).abs().max()) for k in saved) if same_keys else None
        record["against"] = {
            "record": str(against), "same_tensors_bit_for_bit": bool(same_keys and all(torch.equal(saved[k], mine[k]) for k in saved)), "largest_difference_of_a_weight": worst,
            "weights_file_sha256_same": record["weights"]["sha256"] == theirs["weights"]["sha256"], "fingerprint_same": fingerprint == theirs["sim_fingerprint"],
            "loss_first_same": fitted["loss_first"] == theirs["loss_first"], "loss_last_same": fitted["loss_last"] == theirs["loss_last"],
            "threshold_1": [thr1, theirs["threshold"]], "threshold_2": [thr2, theirs["reading_2"]["threshold"]], "select_score_1": [select1, theirs["select_score"]],
            "largest_difference_of_a_score_reading_1": vs.worst_difference(rows1, theirs["per_image"]) if thr1 == theirs["threshold"] else None,
            "largest_difference_of_a_score_reading_2": vs.worst_difference(rows2, theirs["reading_2"]["per_image"]) if thr2 == theirs["reading_2"]["threshold"] else None,
            "highest_output": [top, theirs["output_check"]["highest_output"]], "ceiling": [record["ceiling"], theirs["output_check"]["ceiling"]],
        }
    tmp = out_dir / f"{name}.tmp"
    tmp.write_text(json.dumps(record, indent=1))
    tmp.replace(out_dir / f"{name}.json")
    print(time.strftime("%H:%M:%S", time.gmtime()), f"{name}: {key} {record['primary_1']:.4f} at {thr1} / {record['primary_2']:.4f} at {thr2}; loss {fitted['loss_last']:.4f}; ceiling {record['ceiling']} (top {top:.3f}); "
          f"training {fitted['train_time_s']:.0f} s" + (f"; against the builder's record: {record['against']}" if against is not None else ""), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
