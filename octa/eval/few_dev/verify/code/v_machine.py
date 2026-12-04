"""The rules of the machine and a watch on every file a process opens, for the independent check. No PyTorch here.

  lock()            the queue's own lock (few_dev/logs/pytorch.lock, flock): taken before PyTorch is imported
  wait_free()       blocks while another process has PyTorch loaded (libtorch in /proc/<pid>/maps)
  Watch             an audit hook (sys.addaudithook): every file opened and every folder listed below the folders
                    of the real sets is written down by part (training, validation, TEST, other); with refuse=True
                    an open or a listing of anything but a training or validation file is refused BEFORE it happens
                    (the hook raises), so a test file is never opened by a process that carries the watch.
"""
from __future__ import annotations

import fcntl
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402

LOCK = c.FEW / "logs" / "pytorch.lock"
THREAD_ENV = {"OCTA_EVAL_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
GIARRATANO = c.OCTA / "data" / "giarratano_edinburgh" / "unpacked"
RESTRICTED = c.OCTA / "restricted"
ROSE1 = RESTRICTED / "rose" / "unpacked" / "ROSE" / "ROSE-1"
OCTA500 = c.OCTA / "research" / "repos" / "octa-frnet" / "dataset"


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def other_torch() -> list[tuple[int, str]]:
    found = []
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            if "libtorch" not in (p / "maps").read_text():
                continue
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            continue
        found.append((int(p.name), cmd[:160]))
    return sorted(found)


def lock(what: str, timeout_s: float = 3600.0):  # noqa: ANN201
    f = open(LOCK, "a+")
    t0 = time.time()
    said = False
    while True:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            if not said:
                print(f"{utc()} waiting for the lock of the stage before {what}", flush=True)
                said = True
            if time.time() - t0 > timeout_s:
                raise TimeoutError("the lock was not free in time") from None
            time.sleep(1.0)
    f.seek(0)
    f.truncate()
    f.write(f"pid {os.getpid()}, independent check: {what}, since {utc()} UTC\n")
    f.flush()
    return f


def unlock(f) -> None:  # noqa: ANN001
    f.seek(0)
    f.truncate()
    f.flush()
    fcntl.flock(f, fcntl.LOCK_UN)
    f.close()


def wait_free(what: str, timeout_s: float = 3600.0) -> float:
    t0 = time.time()
    said = False
    while True:
        others = other_torch()
        if not others:
            return time.time() - t0
        if not said:
            print(f"{utc()} waiting before {what}: another process has PyTorch loaded: {others}", flush=True)
            said = True
        if time.time() - t0 > timeout_s:
            raise TimeoutError(f"another process had PyTorch loaded for {timeout_s:.0f} s: {others}")
        time.sleep(0.5)  # a queue that starts its next job in the second its last one ends leaves a gap of about a second: look often enough to see it


def part_of(path: str) -> str | None:
    """'train', 'val', 'TEST' or 'other' for a path below the folders of the real sets; None for any other path."""
    real = os.path.realpath(path)

    def rel(root: Path) -> tuple[str, ...] | None:
        r = os.path.realpath(root)
        if real == r or real.startswith(r + os.sep):
            return Path(real).relative_to(r).parts
        return None

    r = rel(GIARRATANO)
    if r is not None:
        stem = Path(real).stem
        if len(r) == 2 and r[0] in ("original_images", "segmented_images") and stem.isdigit():
            n = str(int(stem))
            for part in ("train", "val", "test"):
                if n in c.FILE_NUMBERS["giarratano"][part]:
                    return "TEST" if part == "test" else part
        return "other"
    r = rel(RESTRICTED)
    if r is not None:
        q = rel(ROSE1)
        if q is not None and len(q) >= 2 and q[1] == "test":
            return "TEST"
        if q is not None and len(q) == 4 and q[0] in ("SVC", "DVC") and q[1] == "train" and Path(real).stem.isdigit():
            n = Path(real).stem
            if n in c.FILE_NUMBERS["rose1_svc"]["train"]:
                return "train"
            if n in c.FILE_NUMBERS["rose1_svc"]["val"]:
                return "val"
        if "test" in real.lower():
            return "TEST"
        return "other"
    r = rel(OCTA500)
    if r is not None:
        stem = Path(real).stem
        if len(r) >= 2 and r[1] == "test":
            return "TEST"
        if len(r) == 4 and r[0] == "OCTA500_3M" and r[1] in ("train", "val") and stem.isdigit():
            if stem in c.FILE_NUMBERS["octa500_3m"]["test"]:
                return "TEST"
            if stem in c.FILE_NUMBERS["octa500_3m"][r[1]]:
                return r[1]
        return "other"
    return None


class Watch:
    def __init__(self, refuse: bool = True) -> None:
        self.refuse = refuse
        self.opened: dict[str, set[str]] = {"train": set(), "val": set(), "TEST": set(), "other": set()}
        self.listed: dict[str, set[str]] = {"train": set(), "val": set(), "TEST": set(), "other": set()}
        self.refused: list[str] = []
        self.events = 0
        sys.addaudithook(self._hook)

    def _hook(self, event: str, args: tuple) -> None:
        if event not in ("open", "os.listdir", "os.scandir", "glob.glob", "os.walk"):
            return
        if not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        try:
            path = os.fsdecode(args[0])
        except Exception:  # noqa: BLE001
            return
        part = part_of(path)
        if part is None:
            return
        self.events += 1
        book = self.opened if event == "open" else self.listed
        if part in ("TEST", "other") and self.refuse:
            self.refused.append(f"{event} {path}")
            raise PermissionError(f"the watch of the independent check refused {event} of {path}: it is no training or validation file of the four tests")
        book[part].add(os.path.realpath(path))

    def report(self) -> dict:
        return {"events": self.events, "opened": {k: len(v) for k, v in self.opened.items()}, "listed": {k: sorted(v) for k, v in self.listed.items() if v},
                "refused": self.refused}
