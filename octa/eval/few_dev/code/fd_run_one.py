"""ONE job of the development form of the few-label test, in a process of its own.

    python -I -B fd_run_one.py few   --test TEST --k K --draw D --init scratch|TAG      one training and its record
    python -I -B fd_run_one.py zero  --test TEST --init TAG                             one saved network read, no training
    python -I -B fd_run_one.py blind --test TEST --k K [--init scratch|TAG] --out FILE  what a cell costs; keeps seconds only
    python -I -B fd_run_one.py starts --test all --spec "TEST=TAG,TAG;TEST=TAG" --out FILE  the saved networks of the starts on real
                                                                                        TRAINING pictures: a ceiling? (no score)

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
import json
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
    ap.add_argument("kind", choices=("few", "zero", "blind", "starts"))
    ap.add_argument("--spec", help="starts: TEST=TAG,TAG;TEST=TAG,...")
    ap.add_argument("--test", required=True)
    ap.add_argument("--k", type=int)
    ap.add_argument("--draw", type=int)
    ap.add_argument("--init", default="scratch")
    ap.add_argument("--out", type=Path, help="blind: the file the seconds are appended to (one JSON object per line)")
    ap.add_argument("--wait", type=float, default=1800.0, help="seconds to wait at most for the lock and for a machine without another PyTorch process")
    args = ap.parse_args()
    if args.kind == "few" and (args.k is None or args.draw is None):
        ap.error("few needs --k and --draw")
    if args.kind == "blind" and (args.k is None or args.out is None):
        ap.error("blind needs --k and --out")
    if args.kind == "starts" and (args.spec is None or args.out is None):
        ap.error("starts needs --spec and --out")
    if args.kind in ("few", "zero"):  # the rules come first: without the addendum nothing is run, and PyTorch is not even loaded
        import fd_plan  # noqa: PLC0415

        try:
            fd_plan.load()
        except (FileNotFoundError, ValueError) as exc:
            say(f"NOT RUN: {exc}")
            return 2
    what = f"{args.kind} {args.test}" + (f" k{args.k}" if args.k is not None else "") + (f" d{args.draw}" if args.draw is not None else "") + f" {args.init}"
    t_start = time.time()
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

            t_imported = time.time()
            if args.kind == "starts":
                rows = []
                for part in args.spec.split(";"):
                    test, tags = part.split("=")
                    for tag in tags.split(","):
                        rows.append(fd_core.start_check(test, tag))
                        r = rows[-1]
                        say(f"start {test} {tag}: " + ("NO SAVED NETWORK" if not r["exists"] else
                            f"highest output {r['highest_output']:.6f}, share of pixels at it {r['mean_share_of_pixels_at_the_highest_output']:.2e} "
                            f"(at each picture's own highest {r['mean_share_of_pixels_at_each_pictures_own_highest']:.2e}), ceiling: {r['ceiling']}; threshold {r['threshold']}"
                            f"{' (END OF GRID)' if r['threshold_at_end_of_grid'] else ''}, marks {r['marks_at_its_threshold']:.4f} of a real training picture"))
                args.out.parent.mkdir(parents=True, exist_ok=True)
                args.out.write_text(json.dumps({"written_utc": fd_machine.utc(), "what": "the saved networks of the starts on real TRAINING pictures; no label, no score",
                                                "starts": rows}, indent=1))
                return 0
            if args.kind == "few":
                rec = fd_core.few_labels_dev(args.test, args.k, args.draw, args.init)
            elif args.kind == "zero":
                rec = fd_core.zero_shot(args.test, args.init)
            else:
                out = fd_core.blind_timing(args.test, args.k, args.init)
                out.update(wall_before_torch_s=round(t_imported - t_start - waited, 2), waited_s=round(waited, 1), process_wall_s=round(time.time() - t_start, 2),
                           nice=os.nice(0), autogroup=Path("/proc/self/autogroup").read_text().strip() if Path("/proc/self/autogroup").exists() else None)
                args.out.parent.mkdir(parents=True, exist_ok=True)
                with open(args.out, "a") as f:
                    f.write(json.dumps(out) + "\n")
                say(f"blind timing {args.test} k{args.k} {args.init}: {out['steps']} steps in {out['train_time_s']:.1f} s, threshold and scoring "
                    f"{out['eval_time_s']:.1f} s, whole process {out['process_wall_s']:.1f} s (waited {waited:.0f} s of it); load average {out['load_average']:.2f}")
                return 0
        except fd_guards.GuardError as exc:
            say(f"REFUSED {what}: {exc}")
            return EXIT_REFUSED
        s, p = rec["summary"], rec["primary"]
        say(f"{rec['name']}: {p} {s[p]['mean']:.4f} +- {s[p]['sd']:.4f} over {rec['n_test']} validation images; dice {s['dice']['mean']:.4f} cldice {s['cldice']['mean']:.4f} "
            f"pred/label fraction {s['pred_fraction']['mean']:.4f}/{s['label_fraction']['mean']:.4f} thr {rec['threshold']} steps {rec['steps']} "
            f"train {rec['train_time_s']:.0f} s eval {rec['eval_time_s']:.1f} s; addendum {rec['addendum_sha256'][:12]}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
