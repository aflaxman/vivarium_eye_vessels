"""E35: the UNTRAINED networks that are handed in as files. Loads PyTorch; trains nothing; opens no picture.

    ( ulimit -v 6000000; nice -n 15 PY -I -B code/lg_make_untrained.py )

Design, section 4.5: `scratch_b` is an untrained network of the job's size built under the seed 7000 + draw
(train.set_seed, models.build, the state dict saved). One file per network (unet, unet_w32) and draw of the labelled
images (0 to 5): 12 files. A thirteenth, the small network built under the seed 100 (= 100 + draw 0, the harness's own
seed of that cell), is the start of the gate's cell `scratch_as_file`: trained as a file it must give the record of the
harness's own from-scratch training again, which shows that handing an untrained file in changes nothing but the weights.

Made BEFORE the addendum is fixed; the plan block names every file by its SHA-256 and a run refuses another file. A file
that is there already is not written again; it must be the network that the seed gives now, tensor for tensor.
untrained/manifest.json: per file the seed, the SHA-256, the parameter count, and how many of its tensors differ from the
native initialisation of its draw (the network that the harness builds under the seed 100 + draw).
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
import fd_machine  # noqa: E402

SEED_B = 7000  # scratch_b: 7000 + draw
SEED_NATIVE = 100  # the harness's cell: 100 + draw
DRAWS = (0, 1, 2, 3, 4, 5)


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def path_of(net: str, seed: int) -> Path:
    return fd_paths.UNTRAINED / f"untrained__{net}__seed{seed}.pt"


def main() -> int:
    lock = fd_machine.TorchLock("untrained networks as files (no training)")
    if not lock.acquire(timeout_s=600.0, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free("untrained networks", say=say, timeout_s=600.0)
        if not free:
            return 75
        import fd_core  # noqa: PLC0415  (installs the guards, loads PyTorch)
        import models  # noqa: PLC0415
        import torch  # noqa: PLC0415
        import train  # noqa: PLC0415

        fd_core.register_networks({"nets": {n: {"channels": list(c), "parameters": p} for n, (c, p) in fd_core.NETS.items()}})
        fd_paths.UNTRAINED.mkdir(parents=True, exist_ok=True)

        def build(net: str, seed: int) -> dict:
            train.set_seed(seed)  # as train.run_and_score does before it builds the network
            return models.build(net).state_dict()

        rows, ok = [], True
        wanted = [(net, SEED_B + d, d, fd_core.fd_plan.SCRATCH_B) for net in fd_core.NETS for d in DRAWS] + [("unet", SEED_NATIVE, 0, fd_core.fd_plan.SCRATCH_AS_FILE)]
        for net, seed, draw, start in wanted:
            state = build(net, seed)
            path = path_of(net, seed)
            if not path.exists():
                torch.save(state, path)
            on_disk = torch.load(path, map_location="cpu", weights_only=True)
            same = set(on_disk) == set(state) and all(torch.equal(on_disk[k], state[k]) for k in state)
            native = build(net, SEED_NATIVE + draw)
            n_diff = sum(not torch.equal(native[k], state[k]) for k in state)
            floats = [k for k in state if state[k].is_floating_point() and state[k].numel() > 1 and state[k].dim() > 1]  # the convolutions; the normalisation starts at 1 and 0 for every seed
            n_conv_diff = sum(not torch.equal(native[k], state[k]) for k in floats)
            row = {"start": start, "net": net, "draw": draw, "seed": seed, "file": str(path), "sha256": fd_core.file_sha256(path), "parameters": int(sum(v.numel() for v in state.values())),
                   "tensors": len(state), "file_is_the_network_of_its_seed": bool(same), "tensors_that_differ_from_the_native_initialisation_of_the_draw": n_diff,
                   "convolutions": len(floats), "convolutions_that_differ_from_the_native_initialisation": n_conv_diff, "native_seed": SEED_NATIVE + draw}
            want_diff = 0 if start == fd_core.fd_plan.SCRATCH_AS_FILE else len(floats)
            row["holds"] = bool(same and n_conv_diff == want_diff and row["parameters"] == fd_core.NETS[net][1])
            ok = ok and row["holds"]
            rows.append(row)
            say(f"{'ok  ' if row['holds'] else 'FAIL'} {path.name}: {row['parameters']} parameters, SHA-256 {row['sha256'][:16]}..., {n_conv_diff} of {len(floats)} convolutions differ from the native "
                f"initialisation of draw {draw} (seed {SEED_NATIVE + draw})")
        shas = [r["sha256"] for r in rows]
        distinct = len(set(shas)) == len(shas)
        doc = {"made_utc": fd_machine.utc(), "torch": torch.__version__, "rule": "train.set_seed(seed); models.build(net).state_dict(); torch.save", "files": rows,
               "no_two_files_alike": distinct, "all_hold": bool(ok and distinct)}
        (fd_paths.UNTRAINED / "manifest.json").write_text(json.dumps(doc, indent=1))
        say(f"{len(rows)} files; no two alike: {distinct}; all hold: {ok and distinct}; {fd_paths.UNTRAINED / 'manifest.json'}")
        return 0 if ok and distinct else 1
    finally:
        lock.release()


if __name__ == "__main__":
    t0 = time.time()
    sys.exit(main())
