"""A cache in which one volume (eye 6006, random, scan 0) was made by the maker of before
addendum 1, under a list that names the table and the maker as they stand now. Three
cases, each held to the steps of the gate that tie a cache to its maker (the gate's own
functions, from the harness as it stands; nothing of the harness is changed):

  1 the old volume swapped in, the cache's list untouched;
  2 the list and the index made anew over the old volume, naming the maker as it stands;
  3 as 2, and the text inside the volume forged to name the maker as it stands.

    EXP3D_CACHE=<planted cache> hold_the_gate_to_it.py OLD_NPZ MADE_DIGEST OUT_JSON
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[3]
sys.path.insert(0, str(EXP / "harness"))
import gate  # noqa: E402
import places  # noqa: E402

FEW = EXP / "harness" / "cache_few"
NAME = "volumes/random/field6006_q0.npz"
cache = Path(os.environ["EXP3D_CACHE"])
assert cache != FEW and str(cache).startswith(str(HERE)), "never the harness's own cache"


def lay_out() -> None:
    """The cache of a few volumes again, every file a link but the list, the index and
    the one volume."""
    if cache.exists():
        shutil.rmtree(cache)
    for path in sorted(FEW.rglob("*")):
        target = cache / path.relative_to(FEW)
        if path.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif path.name in ("index.csv", "digests.json") or str(path.relative_to(FEW)) == NAME:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(path)


def listed_anew() -> None:
    digest = places.sha256_of(cache / NAME)
    listed = json.loads((cache / "digests.json").read_text())
    listed["files"][NAME] = digest
    with open(cache / "index.csv") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if row["file"] == NAME:
            row["sha256"] = digest
            row["bytes"] = str((cache / NAME).stat().st_size)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (cache / "index.csv").write_text(out.getvalue())
    listed["files"]["index.csv"] = places.sha256_of(cache / "index.csv") if "index.csv" in listed["files"] else None
    if listed["files"].get("index.csv") is None:
        listed["files"].pop("index.csv", None)
    (cache / "digests.json").write_text(json.dumps(listed, indent=1))


def steps(made_digest: str) -> dict:
    of_cache = gate.step_cache(True)
    of_table = gate.step_maker_table()
    against = gate.cached_against_made(
        [{"family": "random", "q": 0, "digests": {"volume": made_digest}}], False
    )
    return {
        "step 3, digests of the cache": {
            "passes": of_cache["passes"],
            "files_with_another_digest_or_missing": of_cache["files_with_another_digest_or_missing"],
            "rows_of_the_index_with_another_digest_than_the_list": of_cache[
                "rows_of_the_index_with_another_digest_than_the_list"
            ],
        },
        "step 1b, the maker's table and code against the cache": {
            "passes": of_table["passes"],
            "rows_of_the_index_by_another_maker": of_table["rows_of_the_index_by_another_maker"],
            "volumes_whose_physics_names_another_maker": of_table[
                "volumes_whose_physics_names_another_maker"
            ],
        },
        "step 8, the cached volume against the scan made": against,
    }


def main(old: str, made_digest: str, out: str) -> None:
    found: dict = {"script": "followup/reader/planted/i_cache_by_the_old_maker/hold_the_gate_to_it.py"}
    lay_out()
    found["0 the cache of a few volumes as it is (links)"] = steps(made_digest)
    shutil.copyfile(old, cache / NAME)
    found["1 the old volume swapped in, the list untouched"] = steps(made_digest)
    listed_anew()
    found["2 list and index made anew over the old volume"] = steps(made_digest)
    with np.load(cache / NAME, allow_pickle=False) as held:
        arrays = {name: held[name] for name in held.files}
    physics = json.loads(str(arrays["physics"]))
    physics.update(places.maker_digest())
    physics["table_is_the_file"] = True
    arrays["physics"] = np.array(json.dumps(physics))
    np.savez_compressed(cache / NAME, **arrays)
    listed_anew()
    found["3 as 2, and the text inside the volume forged"] = steps(made_digest)
    found["sha256_of_the_bytes_of_the_old_volume"] = hashlib.sha256(
        np.ascontiguousarray(arrays["volume"]).tobytes()
    ).hexdigest()
    found["sha256_of_the_bytes_of_the_scan_made_by_the_maker_as_it_stands"] = made_digest
    Path(out).write_text(json.dumps(found, indent=1))
    for case, of_case in found.items():
        if isinstance(of_case, dict):
            print(case, "->", {step: value["passes"] for step, value in of_case.items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
