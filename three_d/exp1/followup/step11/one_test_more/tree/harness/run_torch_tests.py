"""Run the tests of ``test_torch.py`` with the Python that holds PyTorch (which has no
pytest): every function whose name begins with ``test_``, one line each.

    ../../../octa/eval/venv/bin/python -B run_torch_tests.py [NAME ...]
"""

from __future__ import annotations

import os
import sys
import time
import traceback
from pathlib import Path

os.environ.setdefault("EXP3D_CACHE", str(Path(__file__).resolve().parent / "cache_few"))

import test_torch  # noqa: E402


def main() -> int:
    wanted = sys.argv[1:]
    passed = failed = skipped = 0
    for name in [name for name in dir(test_torch) if name.startswith("test_")]:
        if wanted and name not in wanted:
            continue
        began = time.time()
        try:
            getattr(test_torch, name)()
        except test_torch.Skipped as why:
            skipped += 1
            print(f"skipped {name}: {why}")
        except Exception:
            failed += 1
            print(f"FAILED  {name}")
            traceback.print_exc()
        else:
            passed += 1
            print(f"passed  {name} ({time.time() - began:.1f} s)")
    print(f"{passed} passed, {failed} failed, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
