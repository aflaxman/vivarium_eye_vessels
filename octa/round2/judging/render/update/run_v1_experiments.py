"""The tables of E3 and E6 (render/reproduce_experiments.py, unchanged) made again with the module of version 2.

    python -I -B run_v1_experiments.py [DEVICE ...]   -> out/reproduce_experiments.json (here), and a comparison
                                                         with version 1's file render/out/reproduce_experiments.json:
                                                         out/reproduce_experiments_against_v1.json

The module beside this file is loaded as `octa_render` before the script is; the script's output folder is
turned to this folder, so that nothing of version 1's results is skipped or written over. Every number of
the new file is then held against the old one: the pixels that differ from the stored pictures of E3 and E6,
and every statistic of the modes experiment and judging (forms all and loss).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
sys.path.insert(0, str(HERE))
import octa_render  # noqa: E402,F401

sys.path.append(str(RENDER))
spec = importlib.util.spec_from_file_location("reproduce_experiments_v1", RENDER / "reproduce_experiments.py")
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)
assert script.R is octa_render and Path(octa_render.__file__).resolve().parent == HERE
script.HERE = HERE
script.main()

new = json.loads((HERE / "out" / "reproduce_experiments.json").read_text())
old = json.loads((RENDER / "out" / "reproduce_experiments.json").read_text())


def differences(a, b, where: str, out: list) -> None:
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a or key not in b:
                out.append(f"{where}/{key}: only in one file")
            else:
                differences(a[key], b[key], f"{where}/{key}", out)
    elif a != b:
        out.append(f"{where}: {a} (version 1) against {b} (version 2)")


found: list = []
for key in sorted(new):
    if key in old:
        differences(old[key], new[key], key, found)
summary = {"entries_compared": [k for k in sorted(new) if k in old], "numbers_that_differ": found,
           "pixels_that_differ_from_the_stored_pictures": {k: [v["experiment_pixels_that_differ_from_the_stored_pictures"], v["experiment_pixels_compared"]] for k, v in new.items()}}
(HERE / "out" / "reproduce_experiments_against_v1.json").write_text(json.dumps(summary, indent=1) + "\n")
print(f"{len(summary['entries_compared'])} entries compared with version 1's file: {len(found)} numbers differ")
for line in found[:20]:
    print("  ", line)
print("pixels that differ from the stored pictures of E3 and E6:", summary["pixels_that_differ_from_the_stored_pictures"])
sys.exit(1 if found or any(v[0] for v in summary["pixels_that_differ_from_the_stored_pictures"].values()) else 0)
