"""One volume by the maker as it was before addendum 1 (the copy in
``volumes_before_addendum_1``): eye 6006, random family, scan 0, written as the old maker
writes a file. Also tried: the old code under the table as it stands now.

    make_old_volume.py OUT_NPZ OUT_JSON
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

EXP = Path(__file__).resolve().parents[4]
OLD = EXP / "volumes_before_addendum_1"
sys.path.insert(0, str(OLD))
import volumes  # noqa: E402  (the old maker)

prefix = EXP.parents[1] / "octa" / "round3" / "combined" / "networks" / "eye6006_3mm_fovea"
said: dict = {"old_maker": str(OLD / "volumes.py")}
new_table = json.loads((EXP / "volumes" / "families.json").read_text())
try:
    eye = volumes.open_eye(prefix, table=new_table)
    made = volumes.scan(eye, "random", 0)
    said["the_old_code_under_the_new_table"] = "ran: " + json.dumps(volumes.digests(made))
except Exception as error:  # the old code cannot read the new table
    said["the_old_code_under_the_new_table"] = (
        f"refused or failed: {type(error).__name__}: {error}"[:400]
    )
    said["where"] = traceback.format_exc().strip().splitlines()[-3:]
eye = volumes.open_eye(prefix)
made = volumes.scan(eye, "random", 0)
volumes.save(made, sys.argv[1])
said["the_old_maker_with_its_own_table"] = {
    "file": sys.argv[1],
    "digests": volumes.digests(made),
    "keys_of_physics": sorted(made.physics),
}
Path(sys.argv[2]).write_text(json.dumps(said, indent=1))
print(json.dumps(said, indent=1)[:1500])
