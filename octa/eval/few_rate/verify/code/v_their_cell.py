"""ONE cell through the BUILDER'S OWN code path, under the checker's watch, in a process of its own.

    python -I -B v_their_cell.py --variant slow --test giarratano --k 20 --draw 1 --init scratch --out FILE

What runs is a byte-for-byte copy of the builder's modules (verify/code_theirs/: fd_core.py, fd_plan.py, fd_paths.py,
fd_guards.py, fd_machine.py, fd_run_one.py), in a root of the checker's own (verify/out/their_root, which holds a
byte-for-byte copy of the builder's addendum.md, so the record carries the same SHA-256). Nothing of the builder's
folder is written; the record lands in verify/out/their_root/runs/.

The checker's own: an audit hook on every open() and every listing below the folders of the real sets (v_common.Watch:
it counts by part and refuses a test file, a file of another set, and any listing), and the comparison of the record
with the builder's record of the same cell, field by field.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
THEIRS = VERIFY / "code_theirs"
ROOT = VERIFY / "out" / "their_root"
os.environ["FEW_RATE_ROOT"] = str(ROOT)  # the builder's own switch for a root that is not the real one
sys.path.insert(0, str(THEIRS))
import fd_paths  # noqa: E402  (the builder's file)

os.environ.update(fd_paths.THREAD_ENV)
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True

import fd_machine  # noqa: E402  (the builder's copy = the first test's file)

_spec = importlib.util.spec_from_file_location("v_common", HERE / "v_common.py")
vc = importlib.util.module_from_spec(_spec)
sys.modules["v_common"] = vc
_spec.loader.exec_module(vc)

VOLATILE = {"eval_time_s", "load_average", "train_time_s", "started_utc", "ended_utc", "wall_s", "written", "written_utc", "strict", "addendum"}
EXIT_BUSY, EXIT_REFUSED = 75, 3


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def differences(a, b, path: str = "") -> list[str]:  # noqa: ANN001
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for key in sorted(set(a) | set(b)):
            if key not in a or key not in b:
                out.append(f"{path}/{key}: only in {'theirs' if key in a else 'mine'}")
            else:
                out += differences(a[key], b[key], f"{path}/{key}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: lengths {len(a)} and {len(b)}"]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += differences(x, y, f"{path}[{i}]")
        return out
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--draw", type=int, required=True)
    ap.add_argument("--init", default="scratch")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--wait", type=float, default=1800.0)
    args = ap.parse_args()
    what = f"checker: the builder's code path, {args.variant} {args.test} k{args.k} d{args.draw} {args.init}"
    assert fd_paths.HERE == THEIRS and fd_paths.ROOT == ROOT.resolve() and not fd_paths.STRICT, (fd_paths.HERE, fd_paths.ROOT, fd_paths.STRICT)
    assert fd_paths.RUNS == ROOT.resolve() / "runs" and fd_paths.TORCH_LOCK == VERIFY / "logs" / "pytorch.lock", (fd_paths.RUNS, fd_paths.TORCH_LOCK)
    sha_mine = hashlib.sha256((ROOT / "addendum.md").read_bytes()).hexdigest()
    sha_theirs = hashlib.sha256((vc.BUILD / "addendum.md").read_bytes()).hexdigest()
    assert sha_mine == sha_theirs, "the addendum of the checker's root is not the builder's"
    for f in ("fd_core.py", "fd_plan.py", "fd_paths.py", "fd_guards.py", "fd_machine.py", "fd_run_one.py"):
        assert hashlib.sha256((THEIRS / f).read_bytes()).hexdigest() == hashlib.sha256((vc.BUILD / "code" / f).read_bytes()).hexdigest(), f"{f} is not the builder's file"

    lock = fd_machine.TorchLock(what)
    if not lock.acquire(timeout_s=args.wait, say=say):
        return EXIT_BUSY
    try:
        free, waited = fd_machine.wait_until_free(what, say=say, timeout_s=args.wait)
        if not free:
            return EXIT_BUSY
        t_start = time.time()
        watch = vc.Watch().install()
        import fd_guards  # noqa: PLC0415

        try:
            import fd_core  # noqa: PLC0415  (the builder's; installs the guards and loads PyTorch)

            assert fd_core.__file__ == str(THEIRS / "fd_core.py"), fd_core.__file__
            rec = fd_core.few_labels_variant(args.variant, args.test, args.k, args.draw, args.init)
        except fd_guards.GuardError as exc:
            say(f"REFUSED BY THE GUARD {what}: {exc}")
            return EXIT_REFUSED
        except vc.WatchRefusal as exc:
            say(f"REFUSED BY THE WATCH {what}: {exc}")
            return EXIT_REFUSED
        name = rec["name"]
        theirs = json.loads((vc.BUILD / "runs" / f"{name}.json").read_text())
        diffs = differences({k: v for k, v in theirs.items() if k not in VOLATILE}, {k: v for k, v in rec.items() if k not in VOLATILE})
        prim = rec["primary"]
        out = {
            "what": what, "record_of_the_checker": str(fd_paths.RUNS / f"{name}.json"), "record_of_the_builder": str(vc.BUILD / "runs" / f"{name}.json"),
            "fields_compared": sorted(k for k in theirs if k not in VOLATILE), "fields_left_out_as_clock_or_path": sorted(VOLATILE),
            "differences": diffs, "identical": not diffs,
            "score": [theirs["summary"][prim]["mean"], rec["summary"][prim]["mean"]], "threshold": [theirs["threshold"], rec["threshold"]],
            "steps": rec["steps"], "lr": rec["lr"], "seed": rec["seed"], "addendum_sha256": rec["addendum_sha256"],
            "watch": watch.census(), "wall_s": round(time.time() - t_start, 1), "waited_s": round(waited, 1), "ended_utc": fd_machine.utc(), "nice": os.nice(0),
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(out, indent=1))
        tmp.replace(args.out)
        say(f"{name}: {prim} {out['score'][1]:.6f} (builder's record {out['score'][0]:.6f}); IDENTICAL TO THE RECORD: {out['identical']} ({len(diffs)} differences); "
            f"watch {watch.census()['distinct_files']}, listings {len(watch.listings)}, refused {len(watch.refused)}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
