"""ONE cell through the colleague's own function, under the checker's watch, in a root of the checker's own.

    python -I -B v_their_cell.py --variant fast|slow --test TEST --k K --draw D --init scratch|START --out FILE

The modules are byte copies of the colleague's (verify/code_theirs/: fd_core.py, fd_plan.py, fd_paths.py, fd_guards.py,
fd_machine.py; their SHA-256 are compared with the files in build/code before anything runs). FEW_EQUAL_ROOT points
to verify/out/their_root/, which holds a byte copy of the colleague's addendum, so the record is written there and
never into the colleague's runs folder. Every open and every listing below the folders of the real sets goes through
an audit hook of the checker's (v_common.Watch): a path of a test part would be refused there before the operating
system is asked. The record is then compared with the colleague's, field by field.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

ROOT = vc.OUT / "their_root"
os.environ["FEW_EQUAL_ROOT"] = str(ROOT)
sys.path.insert(0, str(vc.THEIRS))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
import fd_machine  # noqa: E402

NOT_COMPARED = ("written", "written_utc", "started_utc", "ended_utc", "wall_s", "train_time_s", "eval_time_s", "load_average", "addendum", "strict")


def say(msg: str) -> None:
    print(f"{vc.utc()} {msg}", flush=True)


def differences(a, b, path: str = "") -> list[str]:  # noqa: ANN001
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if path == "" and key in NOT_COMPARED:
                continue
            if key not in a or key not in b:
                out.append(f"{path}/{key}: only in one")
            else:
                out += differences(a[key], b[key], f"{path}/{key}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: lengths {len(a)} and {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += differences(x, y, f"{path}[{i}]")
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--draw", type=int, required=True)
    ap.add_argument("--init", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--wait", type=float, default=1800.0)
    args = ap.parse_args()
    what = f"theirs {args.variant} {args.test} k{args.k} d{args.draw} {args.init}"
    same_code = {f: vc.sha256(vc.THEIRS / f) == vc.sha256(vc.BUILD / "code" / f) for f in ("fd_core.py", "fd_plan.py", "fd_paths.py", "fd_guards.py", "fd_machine.py", "fd_run_one.py")}
    assert all(same_code.values()), f"a copied module is not the colleague's file: {same_code}"
    ROOT.mkdir(parents=True, exist_ok=True)
    if not (ROOT / "addendum.md").exists():
        shutil.copyfile(vc.BUILD / "addendum.md", ROOT / "addendum.md")
    assert vc.sha256(ROOT / "addendum.md") == vc.sha256(vc.BUILD / "addendum.md") == vc.ADDENDUM_SHA
    lock = fd_machine.TorchLock(what)
    if not lock.acquire(timeout_s=args.wait, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free(what, say=say, timeout_s=args.wait)
        if not free:
            return 75
        watch = vc.Watch().install()
        import fd_core  # noqa: PLC0415  (the colleague's module; installs the first test's guards; loads PyTorch)

        assert fd_paths.ROOT == ROOT.resolve() and not fd_paths.STRICT and fd_paths.RUNS == ROOT.resolve() / "runs"
        rec = fd_core.few_labels_equal(args.variant, args.test, args.k, args.draw, args.init)
        theirs_path = vc.RUNS / f"{rec['name']}.json"
        theirs = json.loads(theirs_path.read_text()) if theirs_path.exists() else None
        diff = differences(rec, theirs) if theirs is not None else ["no such record of the colleague's"]
        result = {
            "cell": {"variant": args.variant, "test": args.test, "k": args.k, "draw": args.draw, "init": args.init}, "by": "the colleague's function few_labels_equal(), the checker's watch",
            "record": rec["name"], "dice": rec["summary"]["dice"]["mean"], "dice_in_the_record": None if theirs is None else theirs["summary"]["dice"]["mean"],
            "threshold": rec["threshold"], "steps": rec["steps"], "lr": rec["lr"], "seed": rec["seed"], "trained_on": rec["trained_on"], "scored_ids": rec["scored_ids"],
            "fields_not_compared": list(NOT_COMPARED), "fields_that_differ": diff[:40], "n_fields_that_differ": len(diff), "identical": theirs is not None and not diff,
            "watch": watch.counts(), "code_is_the_colleagues": same_code, "written_utc": vc.utc(),
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        tmp = args.out.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=1))
        tmp.replace(args.out)
        say(f"{what}: Dice {result['dice']:.6f} (record {result['dice_in_the_record']}), identical to the record: {result['identical']} ({len(diff)} fields differ); "
            f"opened below the real sets: {result['watch']}")
        return 0
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
