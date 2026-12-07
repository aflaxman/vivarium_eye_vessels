"""C5 on one scan made by a maker in a given folder: every file the making opens is noted
by an audit hook and handed, with the loaded modules and the maker's source, to the
maker's own ``checks.c5``; the digest of the volume is printed to be held against the
digest that the maker as it stands gives for the same scan. Eye 6006, never a test eye.

    c5_by_the_reader.py MAKER_FOLDER FAMILY Q OUT_JSON
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

MAKER = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(MAKER))
OPENED: list[str] = []


def note(event: str, args: tuple) -> None:
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        OPENED.append(os.path.abspath(os.fsdecode(args[0])))


sys.addaudithook(note)
import checks  # noqa: E402
import volumes  # noqa: E402

EYE = 6006
networks = MAKER.parents[2] / "octa" / "round3" / "combined" / "networks"
made = volumes.scan(volumes.open_eye(networks / f"eye{EYE}_3mm_fovea"), sys.argv[2], int(sys.argv[3]))
loaded = [m.__file__ for m in list(sys.modules.values()) if getattr(m, "__file__", None)]
found = checks.c5((MAKER / "volumes.py").read_text(), loaded, list(OPENED))
out = {
    "script": "followup/reader/c5_by_the_reader.py",
    "maker": str(MAKER),
    "eye": EYE,
    "family": sys.argv[2],
    "q": int(sys.argv[3]),
    "instrument_seed": made.physics["instrument_seed"],
    "digests": volumes.digests(made),
    "voxels_with_tail_label": int(made.tail_label.sum()),
    "files_opened": len(OPENED),
    "C5": {k: v for k, v in found.items() if k != "check"},
}
Path(sys.argv[4]).write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("digests", "voxels_with_tail_label", "files_opened")}))
print("C5 (a) passes:", found["passes_a"], "| imports of the truth:", found["imports_of_the_truth"],
      "| files opened in the truth:", found["files_opened_in_the_truth"])
