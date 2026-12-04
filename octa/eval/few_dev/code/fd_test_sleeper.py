"""For the tests of the queue: a process that has PyTorch loaded for some seconds and does nothing with it.

    python -I -B fd_test_sleeper.py SECONDS READY_FILE [--no-lock]

It waits for a machine without another PyTorch process before it loads PyTorch, and takes the lock of the stage first
like every process of this stage. With --no-lock it stands for a FOREIGN process (another stage's reading of a
network), which knows nothing of that lock: the tests use it to see that a job of this stage waits for such a process.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
import fd_machine  # noqa: E402

lock = None if "--no-lock" in sys.argv else fd_machine.TorchLock("the sleeper of the queue's tests")
if lock is not None and not lock.acquire(timeout_s=1800.0):
    sys.exit(75)
free, _ = fd_machine.wait_until_free("the sleeper of the queue's tests", timeout_s=1800.0)
if not free:
    sys.exit(75)
import torch  # noqa: F401, E402

Path(sys.argv[2]).write_text(str(os.getpid()))
time.sleep(float(sys.argv[1]))
