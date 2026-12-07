"""Run ``../final2/hold.py`` as it stands, with one thing set otherwise: its record
``held.json`` is written into this folder and not beside the script, so that nothing of
``final2`` is written over. The text that is held is ``../final2/text_of_step_0.md``, and the
files that are read are those that ``hold.py`` names. Run with ``-I -B``.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "final2" / "hold.py"


def main() -> int:
    spec = importlib.util.spec_from_file_location("hold_of_final2", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.TEXT == SCRIPT.parent / "text_of_step_0.md"
    assert module.STEP == HERE.parent
    module.HERE = HERE
    return int(module.main())


if __name__ == "__main__":
    sys.exit(main())
