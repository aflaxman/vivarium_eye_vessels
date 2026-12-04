"""ONE job of the third few-label experiment, in a process of its own.

    python -I -B fd_run_one.py few  --variant fast|slow --test TEST --k K --draw D --init scratch|START
    python -I -B fd_run_one.py zero --test TEST --init START[+START...]      readings before any label, no training

A copy of eval/few_rate/build/code/fd_run_one.py; the variants are `fast` and `slow`, the function is
few_labels_equal(), and the kind `zero` of the first test is back: the readings of saved networks before any label,
several in ONE process (so that they cost the machine one turn, not one each). The changes are listed in ../log.md
and logs/diff_fd_run_one.txt.

Before PyTorch is loaded the process (1) sets one thread, (2) takes the lock of this stage (logs/pytorch.lock: no
two processes of this stage ever have PyTorch loaded together) and (3) waits until no other process on the machine
has PyTorch loaded (at most --wait seconds). The queue (fd_queue.py) has looked already; this is the second look, at
the last moment, and it also holds when the command is started by hand.

Exit status: 0 done (the record exists); 75 the machine or the lock was not free in time (nothing was run; try
again); 3 refused by a guard (GuardError: nothing was trained, scored or written); 2 no addendum (nothing was run,
PyTorch was not loaded); 1 anything else.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)  # before NumPy or PyTorch is imported: one thread, as in every record of the harness
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True  # nothing is written into eval/code, not even a cache

import fd_machine  # noqa: E402

EXIT_BUSY, EXIT_REFUSED = 75, 3


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=("few", "zero"))
    ap.add_argument("--variant", default="zero")
    ap.add_argument("--test", required=True)
    ap.add_argument("--k", type=int, default=0)
    ap.add_argument("--draw", type=int, default=0)
    ap.add_argument("--init", default="scratch")
    ap.add_argument("--wait", type=float, default=1800.0, help="seconds to wait at most for the lock and for a machine without another PyTorch process")
    args = ap.parse_args()
    import fd_plan  # noqa: PLC0415  the rules come first: without the addendum nothing is run, and PyTorch is not even loaded

    try:
        fd_plan.load()
    except (FileNotFoundError, ValueError) as exc:
        say(f"NOT RUN: {exc}")
        return 2
    what = f"{args.kind} {args.variant} {args.test} k{args.k} d{args.draw} {args.init}"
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
            import fd_core  # noqa: PLC0415  (loads PyTorch; from here on this process counts as a training for everyone else)

            if args.kind == "zero":
                for init in args.init.split("+"):
                    rec = fd_core.zero_shot(args.test, init)
                    s, p = rec["summary"], rec["primary"]
                    say(f"{rec['name']}: {p} {s[p]['mean']:.4f} +- {s[p]['sd']:.4f} over {rec['n_test']} validation images before any label; thr {rec['threshold']}; "
                        f"largest difference to its own record {rec['largest_difference_to_that_record']:.3g}; addendum {rec['addendum_sha256'][:12]}")
                return 0
            rec = fd_core.few_labels_equal(args.variant, args.test, args.k, args.draw, args.init)
        except fd_guards.GuardError as exc:
            say(f"REFUSED {what}: {exc}")
            return EXIT_REFUSED
        s, p = rec["summary"], rec["primary"]
        say(f"{rec['name']}: {p} {s[p]['mean']:.4f} +- {s[p]['sd']:.4f} over {rec['n_test']} validation images; trained images {rec['select_score']:.4f}; "
            f"loss first/last {rec['loss_first']:.4f}/{rec['loss_last']:.4f}; pred/label fraction {s['pred_fraction']['mean']:.4f}/{s['label_fraction']['mean']:.4f} "
            f"thr {rec['threshold']} steps {rec['steps']} lr {rec['lr']:g} train {rec['train_time_s']:.0f} s eval {rec['eval_time_s']:.1f} s; addendum {rec['addendum_sha256'][:12]}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
