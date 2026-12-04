"""Is eng_lib.safe_response the table that the prototype's labels.response makes?

    python test_safe_response.py PRESET OUT.json

Computes the table of one preset twice in one process, nothing cached: by eng_lib.safe_response
(peak memory read, counter reset), then by the prototype's labels.response; compares every number.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import eng_lib as el  # noqa: E402


def main() -> None:
    oi, lb = el.physics_modules()
    preset = oi.PRESETS[sys.argv[1]]
    result: dict = {"preset": preset.name, "field_mm": preset.field_mm}
    with tempfile.TemporaryDirectory() as folder:
        clock = el.Clock()
        mine, computed = el.safe_response(oi, lb, preset, Path(folder) / "mine.json")
        result["mine_s"], result["mine_cpu_s"] = clock.lap()
        result["mine_peak_mb"], result["mine_computed"] = el.peak_mb(), computed
        el.reset_peak()
        theirs = lb.response(preset)
        result["theirs_s"], result["theirs_cpu_s"] = clock.lap()
        result["theirs_peak_mb"] = el.peak_mb()
    result["same_key"] = mine["key"] == theirs["key"]
    result["identical"] = all(mine[k] == theirs[k] for k in ("lumen_um", "width_um", "peak"))
    result["largest_difference"] = max(abs(a - b) for k in ("lumen_um", "width_um", "peak") for a, b in zip(mine[k], theirs[k])) if len(mine["lumen_um"]) == len(theirs["lumen_um"]) else None
    result["rows"] = len(mine["lumen_um"])
    Path(sys.argv[2]).write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
