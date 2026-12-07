"""The SHA-256 of the arrays inside the volumes of ``harness/cache_few`` (eyes 6001 to 6006
and tube fields 7001 and 7006; no test eye), with the maker's digest and the addenda that
each volume names: to show that naming an addendum in the maker's table changes what a
volume says of its maker and not one byte of its arrays.

    arrays_of_the_few.py OUT_JSON
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

FEW = Path(__file__).resolve().parents[2] / "harness" / "cache_few"
TEST_EYES = ("field6007", "field6008")

found = {}
for path in sorted((FEW / "volumes").glob("*/field*_q*.npz")):
    if path.name.startswith(TEST_EYES):
        raise SystemExit(f"{path} is of a test eye: not opened.")
    with np.load(path, allow_pickle=False) as held:
        physics = json.loads(str(held["physics"]))
        found[str(path.relative_to(FEW))] = {
            "file_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "volume_sha256": hashlib.sha256(
                np.ascontiguousarray(held["volume"]).tobytes()
            ).hexdigest(),
            "tail_bits_sha256": hashlib.sha256(
                np.ascontiguousarray(held["tail_bits"]).tobytes()
            ).hexdigest(),
            "maker_sha256": physics.get("maker_sha256"),
            "addenda_in_force": [entry.get("name") for entry in physics["addenda_in_force"]],
            "instrument_seed": physics.get("instrument_seed", physics.get("seed")),
        }
Path(sys.argv[1]).write_text(json.dumps(found, indent=1) + "\n")
print(len(found), "volumes")
