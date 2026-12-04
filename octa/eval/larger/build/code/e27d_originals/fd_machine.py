"""The rules of the machine, for every process of this stage. This module loads no PyTorch.

  - NEVER two trainings at once, and nothing else may load PyTorch while a training runs. So:
      other_torch_processes()   the processes on the machine that have PyTorch in their memory map (libtorch in
                                /proc/<pid>/maps: how the transfer queue and grader/code/harness_check_full.sh look)
      wait_until_free()         blocks until there is none (and no file PAUSE), or gives up after a time
      TorchLock                 a lock of this stage's own (flock on logs/pytorch.lock): a process of this stage takes
                                it BEFORE it imports PyTorch and holds it until it ends, so that two processes of this
                                stage (a training, a zero-shot reading, a planted test, a timing run) can never have
                                PyTorch loaded together, whoever started them
  - utc()                       the clock, for every line that is logged
"""
from __future__ import annotations

import fcntl
import os
import time
from pathlib import Path

import fd_paths

POLL_S = 3.0


def utc(fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    return time.strftime(fmt, time.gmtime())


def load1() -> float:
    return os.getloadavg()[0]


def _parent_of(pid: int) -> int:
    return int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])


def other_torch_processes(ignore_children_of: int | None = None) -> list[tuple[int, str]]:
    """(pid, command) of every process but this one that has PyTorch loaded. With `ignore_children_of`, the children
    of that process are left out (the queue's own child is not "another" process)."""
    found = []
    me = os.getpid()
    for p in Path("/proc").iterdir():
        if not p.name.isdigit() or int(p.name) == me:
            continue
        try:
            maps = (p / "maps").read_text()
            if "libtorch" not in maps:
                continue
            if ignore_children_of is not None and _parent_of(int(p.name)) == ignore_children_of:
                continue
            cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except (OSError, ValueError, IndexError):
            continue  # the process ended meanwhile, or it is not ours to read
        found.append((int(p.name), cmd[:200]))
    return sorted(found)


def wait_until_free(what: str, say=print, timeout_s: float | None = None, ignore_children_of: int | None = None, stop_file: Path | None = None,
                    pause_file: Path | None = None) -> tuple[bool, float]:
    """Wait until no other process has PyTorch loaded and no PAUSE file lies there. Returns (free, seconds waited);
    free is False when the time ran out or the STOP file appeared while waiting."""
    t0 = time.time()
    said = None
    while True:
        others = other_torch_processes(ignore_children_of)
        paused = pause_file is not None and pause_file.exists()
        reason = "the file PAUSE" if paused else f"another process has PyTorch loaded: {others}" if others else None
        if reason is None:
            waited = time.time() - t0
            if said is not None:
                say(f"waited {waited:.0f} s before {what}; load average now {load1():.2f}")
            return True, waited
        kind = reason.split(":")[0]
        if kind != said:
            say(f"waiting before {what}: {reason}")
            said = kind
        if stop_file is not None and stop_file.exists():
            return False, time.time() - t0
        if timeout_s is not None and time.time() - t0 >= timeout_s:
            say(f"gave up waiting before {what} after {time.time() - t0:.0f} s: {reason}")
            return False, time.time() - t0
        time.sleep(POLL_S)


class TorchLock:
    """The lock of this stage: taken before PyTorch is imported, held until the process ends (or the block is left)."""

    def __init__(self, what: str) -> None:
        self.what = what
        self.file = None

    def acquire(self, timeout_s: float = 3600.0, say=print) -> bool:
        fd_paths.TORCH_LOCK.parent.mkdir(parents=True, exist_ok=True)
        self.file = open(fd_paths.TORCH_LOCK, "a+")
        t0 = time.time()
        said = False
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
        self.file.write(f"pid {os.getpid()}, {self.what}, since {utc()} UTC\n")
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

    def __enter__(self) -> "TorchLock":
        if not self.acquire():
            raise TimeoutError(f"the lock of this stage ({fd_paths.TORCH_LOCK}) was not free in time for {self.what}")
        return self

    def __exit__(self, *exc) -> None:
        self.release()
