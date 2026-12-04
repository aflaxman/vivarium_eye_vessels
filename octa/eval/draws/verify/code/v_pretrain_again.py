"""ONE pre-training made again by the checker: the NULL set, seed 0, by the route of the TREE BUILDER (the harness's
train.run_and_score, as tt_core.train_one calls it), held against the saved network null_s0, which the tree check made
by direct calls of the harness's functions (v_train.py). Loads PyTorch and trains: through vq_queue.py only.

    python -I -B v_pretrain_again.py  ->  verify/work/pretrain_again.json, verify/work/pretrain/null2_octa500_3m_s0.pt

It asks two things at once: is the saved network the network that the null set, the recipe of the records (2,000 steps
at 0.002, batch 4, windows of 96 px, the first 87 pictures, seed 0) and the harness as it lies now give; and does it
matter which of the two callers made a network. The network is trained on simulated pictures alone (it may be kept);
the real validation part is only scored (behind the builder's guards), as in the records. The file has the name of
the saved one because torch.save writes the file's stem into the archive: two files of the same tensors under two
names have two SHA-256.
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

TEST, SEED, STEPS, LR = "octa500_3m", 0, 2000, 0.002
VERIFY = fd_paths.REAL_ROOT
OUT = VERIFY / "work" / "pretrain_again.json"
START = "null_s0"


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def main() -> int:
    plan, sha = fd_plan.load()
    start = plan["starts"][TEST][START]
    lock = fd_machine.TorchLock("a pre-training made again by the check")
    if not lock.acquire(timeout_s=1800.0, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free("a pre-training made again by the check", say=say, timeout_s=1800.0)
        if not free:
            return 75
        import fd_guards as guards  # noqa: PLC0415

        guards.install()
        import fd_core  # noqa: PLC0415  (harness_call: the record stays in memory, nothing goes into the harness's folders)
        import datasets  # noqa: PLC0415
        import experiments as ex  # noqa: PLC0415
        import simset  # noqa: PLC0415
        import torch  # noqa: PLC0415
        import train  # noqa: PLC0415

        t_start = time.time()
        assert torch.get_num_threads() == 1 and train.BATCH == 4 and ex.STEPS_SIM == STEPS and ex.LR_SCRATCH == LR, "the constants of the harness are not those of the records"
        old = json.loads(Path(start["record"]).read_text())
        folder = Path(old["set_folder"])
        assert folder == fd_paths.TREES / "verify" / "work" / "null2" / "sets" / "U" / "g1lumen_units_inner", folder
        info = datasets.INFO[TEST]
        fingerprint = simset.fingerprint(folder, info.policy)
        val_s, warnings = simset.load(folder, info, "val")
        train_s, _ = simset.load(folder, info, "train")
        real_val = guards.load_part(TEST, "val")
        guards.check_scored(guards.real_split(TEST), real_val)
        weights = VERIFY / "work" / "pretrain" / Path(start["file"]).name
        weights.parent.mkdir(parents=True, exist_ok=True)
        with fd_core.harness_call(select=val_s, scored=real_val) as box:
            train.run_and_score(Path(start["file"]).stem, info, "unet", train_s, val_s, real_val, STEPS, LR, SEED, {}, save_weights=weights)
        rec = box["record"]
        assert not train.record_path(Path(start["file"]).stem).exists(), "a record went into the harness's runs folder"
        saved = torch.load(start["file"], map_location="cpu", weights_only=True)
        mine = torch.load(weights, map_location="cpu", weights_only=True)
        same_keys = list(saved) == list(mine)
        bit_for_bit = bool(same_keys and all(torch.equal(saved[k], mine[k]) for k in saved))
        worst = max(float((saved[k].float() - mine[k].float()).abs().max()) for k in saved) if same_keys else None
        old_rows = {r["sid"]: r for r in old["per_image_1"]}
        worst_score = max(abs(v - old_rows[row["sid"]][key]) for row in rec["per_image"] for key, v in row.items() if key != "sid")
        out = {
            "what": "the null set, seed 0, trained again through train.run_and_score (the tree builder's route); held against the saved network null_s0 (made by the tree check's direct calls)",
            "set_folder": str(folder), "fingerprint": fingerprint, "fingerprint_is_the_records": fingerprint == old["sim_fingerprint"], "warnings": warnings,
            "n_train": len(train_s), "n_select": len(val_s), "first_and_last_training_picture": [train_s[0].sid, train_s[-1].sid], "threshold_pictures": [s.sid for s in val_s],
            "steps": STEPS, "lr": LR, "seed": SEED, "batch": train.BATCH, "crop": info.crop, "threads": torch.get_num_threads(),
            "saved_file": start["file"], "saved_sha256": hashlib.sha256(Path(start["file"]).read_bytes()).hexdigest(), "addendum_sha256_of_the_saved_file": start["sha256"],
            "my_file": str(weights), "my_sha256": hashlib.sha256(weights.read_bytes()).hexdigest(),
            "same_tensors_bit_for_bit": bit_for_bit, "largest_difference_of_a_weight": worst,
            "loss_first": [rec["loss_first"], old["loss_first"]], "loss_last": [rec["loss_last"], old["loss_last"]],
            "threshold": [rec["threshold"], old["threshold_1"]], "select_score": [rec["select_score"], old["select_score_1"]],
            "dice_mean": [rec["summary"]["dice"]["mean"], old["primary_1"]], "largest_difference_of_a_score": worst_score,
            "train_time_s": rec["train_time_s"], "wall_s": round(time.time() - t_start, 1), "torch": torch.__version__, "written_utc": fd_machine.utc(),
        }
        out["my_sha256_is_the_saved_files"] = out["my_sha256"] == out["saved_sha256"]
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(out, indent=1))
        tmp.replace(OUT)
        say(f"null set, seed 0, trained again: bit for bit the saved network: {bit_for_bit} (largest difference of a weight {worst}); file SHA-256 the same: {out['my_sha256_is_the_saved_files']}; "
            f"Dice {rec['summary']['dice']['mean']:.6f} at {rec['threshold']} against the record's {old['primary_1']:.6f} at {old['threshold_1']}; largest difference of a score {worst_score:.3g}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
