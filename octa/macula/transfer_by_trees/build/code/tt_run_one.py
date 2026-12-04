"""ONE job of the experiment, in a process of its own.

    EVAL_PY -I -B tt_run_one.py train     --root U|S|Bs --test TEST --seed N       one training and its record
    EVAL_PY -I -B tt_run_one.py reference --test TEST --tag TAG --seed N           one saved network of an existing set read; no training
    EVAL_PY -I -B tt_run_one.py check     --set FOLDER --tag TAG                   the harness's own `evaluate_simulated.py --check-only`
                                                                                   (it loads PyTorch, so it runs under the same lock and wait)

Before PyTorch is loaded the process (1) sets one thread, (2) takes the lock of this stage (logs/pytorch.lock of the real
folder: no two processes of this stage ever have PyTorch loaded together) and (3) waits until no other process on the
machine has PyTorch loaded (libtorch in /proc/<pid>/maps, as the queues before this one look; at most --wait seconds).
The queue (tt_queue.py) has looked already; this is the second look, at the last moment, and it also holds when the
command is started by hand.

Exit status: 0 done (the record exists); 75 the machine or the lock was not free in time (nothing was run; try again);
3 refused by a guard (nothing was trained, scored or written); 2 no addendum (PyTorch was not loaded); 1 anything else.
"""
from __future__ import annotations

import argparse
import fcntl
import os
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402

THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
os.environ.update(THREAD_ENV)  # before NumPy or PyTorch is imported: one thread, as in every record of the harness
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.path.insert(0, str(tt_plan.FEW_DEV_CODE))
import fd_machine  # noqa: E402  (the few-label test's: other_torch_processes, wait_until_free; no PyTorch, writes nothing)

EXIT_BUSY, EXIT_REFUSED = 75, 3


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


class TorchLock:
    """The lock of this stage (flock): taken before PyTorch is imported, held until the process ends."""

    def __init__(self, what: str) -> None:
        self.what, self.file = what, None

    def acquire(self, timeout_s: float) -> bool:
        tt_plan.TORCH_LOCK.parent.mkdir(parents=True, exist_ok=True)
        self.file = open(tt_plan.TORCH_LOCK, "a+")
        t0, said = time.time(), False
        while True:
            try:
                fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if not said:
                    self.file.seek(0)
                    say(f"waiting for the lock of this stage before {self.what}: held by [{self.file.read().strip()}]")
                    said = True
                if time.time() - t0 >= timeout_s:
                    self.file.close()
                    self.file = None
                    return False
                time.sleep(1.0)
        self.file.seek(0)
        self.file.truncate()
        self.file.write(f"pid {os.getpid()}, {self.what}, since {fd_machine.utc()} UTC\n")
        self.file.flush()
        return True

    def release(self) -> None:
        if self.file is not None:
            try:
                self.file.seek(0)
                self.file.truncate()
                self.file.flush()
                fcntl.flock(self.file, fcntl.LOCK_UN)
            finally:
                self.file.close()
                self.file = None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=("train", "reference", "check"))
    ap.add_argument("--root")
    ap.add_argument("--test")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--tag")
    ap.add_argument("--set", dest="folder", type=Path)
    ap.add_argument("--wait", type=float, default=1800.0, help="seconds to wait at most for the lock and for a machine without another PyTorch process")
    args = ap.parse_args()
    if args.kind == "train" and (args.root is None or args.test is None or args.seed is None):
        ap.error("train needs --root, --test and --seed")
    if args.kind == "reference" and (args.test is None or args.tag is None or args.seed is None):
        ap.error("reference needs --test, --tag and --seed")
    if args.kind == "check" and (args.folder is None or args.tag is None):
        ap.error("check needs --set and --tag")
    if args.kind in ("train", "reference"):  # the rules come first: without the addendum nothing is run, and PyTorch is not even loaded
        try:
            tt_plan.load()
        except (FileNotFoundError, ValueError) as exc:
            say(f"NOT RUN: {exc}")
            return 2
    what = " ".join(str(v) for v in (args.kind, args.root, args.test, args.tag, None if args.seed is None else f"s{args.seed}", args.folder and args.folder.name) if v is not None)
    lock = TorchLock(what)
    if not lock.acquire(args.wait):
        say(f"NOT RUN {what}: the lock of this stage was not free within {args.wait:.0f} s")
        return EXIT_BUSY
    try:
        free, waited = fd_machine.wait_until_free(what, say=say, timeout_s=args.wait)
        if not free:
            say(f"NOT RUN {what}: another process had PyTorch loaded for {waited:.0f} s")
            return EXIT_BUSY
        if args.kind == "check":  # the harness's real command, as it stands; --check-only stops before a real picture is loaded and writes no record
            done = subprocess.run([str(tp.EVAL_PY), "-I", "-B", str(tt_plan.HARNESS / "evaluate_simulated.py"), "--set", str(args.folder), "--tag", args.tag, "--check-only"],
                                  capture_output=True, text=True, env=dict(os.environ))
            text = " | ".join(line for line in (done.stdout + done.stderr).splitlines() if line.strip() and "Warning" not in line)
            say(f"harness check of {args.folder.name} as {args.tag}: exit {done.returncode}: {text[:600]}")
            return 0 if done.returncode == 0 else 1
        import fd_guards  # noqa: PLC0415

        try:
            import tt_core  # noqa: PLC0415  (loads PyTorch; from here on this process counts as a training for everyone else)

            if args.kind == "train":
                rec = tt_core.train_one(args.root, args.test, args.seed)
            else:
                rec = tt_core.reference_row(args.test, args.tag, args.seed)
        except fd_guards.GuardError as exc:
            say(f"REFUSED {what}: {exc}")
            return EXIT_REFUSED
        s, p, r2 = rec["summary"], rec["primary"], rec["reading_2"]
        say(f"{rec['name']}: {p} {s[p]['mean']:.4f} +- {s[p]['sd']:.4f} over {rec['n_test']} validation images at thr {rec['threshold']}"
            f"{' (END OF GRID)' if rec['threshold_at_end_of_grid'] else ''}; reading 2: {r2['summary'][p]['mean']:.4f} at thr {r2['threshold']}"
            f"{' (END OF GRID)' if r2['threshold_at_end_of_grid'] else ''}; pred/label fraction {s['pred_fraction']['mean']:.4f}/{s['label_fraction']['mean']:.4f}; "
            f"ceiling {rec['output_check']['ceiling']}; steps {rec['steps']}, train {rec.get('train_time_s', 0):.0f} s; addendum {rec['addendum_sha256'][:12]}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
