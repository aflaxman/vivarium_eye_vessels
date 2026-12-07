"""Make the scans, truth files, pictures and tube fields that the queue of experiment
3D-1 reads, once, with a list of their digests.

    make_cache.py                 # the 222 volumes: table 2.3 and addendum 1, E.1
    make_cache.py --few 6001/random/0 6006/held/0 7001/random/0 --root DIR

Runs under the instrument's Python (it calls the volume maker and the truth raster):

    PYTHONPATH=../src_octa/src /opt/vev/bin/python -B make_cache.py ...

The whole cache is made only when ``protocol/READY_FOR_THE_CACHE.md`` exists (amendment
A12); ``--few`` makes the scans named, for building and testing, in a directory that is
not the cache of the queue. A file that the index already holds with its digest is not
made again, unless the maker that made it is not the maker as it stands. Simulated fields
only: nothing real is read.

Every scan carries the digests of the maker's code and table in its ``physics``
(``volumes.maker_digest()``); the index holds them for every volume and ``digests.json``
for the cache, so that the gate can hold the cache against the maker as it stands (first
gate, fault 7). The whole cache is not made while the maker's table does not name every
addendum in force: naming one changes the table and so the digest of every volume.

In the cache: ``volumes/{family}/field{e}_q{q}.npz`` (the file of the protocol's 12.5),
``pictures/field{e}_q{q}.npy`` (the instrument's own picture of the slab ``all``, eyes
only), ``truth/field{e}.npz`` (the arrays of 12.4; ``lumen`` as half floats),
``tubes/`` (``table.csv.gz``, the groups and the networks of the tube fields), ``index.csv``
and ``digests.json``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

import places

for _path in (places.VOLUMES_CODE,):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

PHYSICS_COLUMNS = (
    "instrument_seed",
    "W_um",
    "G_um",
    "m",
    "D_um",
    "f",
    "composition",
    "c_um",
    "noise_r",
    "noise_p",
    "maker_sha256",
    "table_is_the_file",
)
INDEX_COLUMNS = ("set", "family", "field", "q", "file", "sha256", "bytes") + PHYSICS_COLUMNS


def physics_row(physics: dict[str, Any]) -> dict[str, Any]:
    """The numbers of a scan for the index, by the names of ``PHYSICS_COLUMNS``; a name
    that the maker's ``physics`` writes otherwise is looked for under its other names."""
    other = {
        "instrument_seed": ("instrument_seed", "seed", "seed_of_the_instrument"),
        "W_um": ("W_um", "W", "w_um"),
        "G_um": ("G_um", "G", "g_um"),
        "m": ("m",),
        "D_um": ("D_um", "D", "d_um"),
        "f": ("f",),
        "composition": ("composition",),
        "c_um": ("c_um", "c"),
        "noise_r": ("noise_r", "r"),
        "noise_p": ("noise_p", "p"),
        "maker_sha256": ("maker_sha256",),
        "table_is_the_file": ("table_is_the_file",),
    }
    return {
        name: next((physics[key] for key in keys if key in physics), "")
        for name, keys in other.items()
    }


def write_truth(truth: dict[str, np.ndarray], path: Path, npz_bytes: Any) -> str:
    """The truth arrays of a field as one file; ``lumen`` is kept as half floats."""
    arrays = {name: np.asarray(array) for name, array in truth.items()}
    arrays["lumen"] = arrays["lumen"].astype(np.float16)
    data = npz_bytes(arrays)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def make_tube_table(root: Path, log: Any) -> tuple[Any, np.ndarray, dict[str, float]]:
    """The table of the tube fields, their targets and their layer planes, from the five
    training eyes; written under ``tubes/`` and read back."""
    import pandas as pd

    import tube_fields
    import volumes

    table_path = root / "tubes" / "table.csv.gz"
    groups_path = root / "tubes" / "groups.json"
    if table_path.exists() and groups_path.exists():
        table = pd.read_csv(table_path)
        planes = json.loads(groups_path.read_text())["planes_um"]
        return table, tube_fields.targets(table), planes
    eyes = {}
    for number in places.EYES_TRAIN:
        eyes[number] = volumes.open_eye(places.network_prefix(number))
        log(f"opened eye {number} for the tube table")
    table = tube_fields.write_table(tube_fields.table_of(eyes), table_path)
    planes = tube_fields.surface_planes(eyes)
    target = tube_fields.targets(table)
    groups = {
        "planes_um": planes,
        "summary": tube_fields.summary(table, target, planes),
        "table_sha256": places.sha256_of(table_path),
    }
    groups_path.write_text(json.dumps(groups, indent=1))
    return table, target, planes


def make_tube_field(number: int, root: Path, log: Any) -> dict[str, Any]:
    import tube_fields

    prefix = places.network_prefix(number, root)
    counts_path = Path(str(prefix) + "_counts.json")
    if Path(str(prefix) + ".json").exists() and counts_path.exists():
        return json.loads(counts_path.read_text())
    table, target, planes = make_tube_table(root, log)
    nodes, segments, meta, layers, counts = tube_fields.make_field(
        number, table, target, planes
    )
    tube_fields.write_network(prefix, nodes, segments, meta, layers)
    counts_path.write_text(json.dumps(counts, indent=1))
    log(f"tube field {number}: {counts['pieces']} pieces in {sum(counts['tubes'])} tubes")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", default=None, help="the directory of the cache")
    parser.add_argument("--few", nargs="*", default=None, help="FIELD/FAMILY/Q ...")
    args = parser.parse_args()
    few = args.few is not None
    root = (
        Path(args.root) if args.root else places.HARNESS / ("cache_few" if few else "cache")
    )
    if few and root.resolve() == (places.HARNESS / "cache").resolve():
        print("A cache of a few volumes is not made in the place of the queue's cache.")
        return 2
    not_ready = None if few else places.ready_refusal()
    if not_ready:
        print(
            f"No cache of volumes is made (amendment A12, point 3): {not_ready} "
            "Use --few for building and testing."
        )
        return 2
    places.guard("make")
    import joined
    import volumes

    started = time.time()

    def log(text: str) -> None:
        print(f"[{places.utc()} {time.time() - started:7.1f} s] {text}", flush=True)

    if few:
        rows = []
        for item in args.few:
            field, family, q = item.split("/")
            if family not in places.CACHE_FAMILIES:
                print(f"{family!r} is no family; the families are {places.CACHE_FAMILIES}.")
                return 2
            if int(field) in places.EYES_TEST:
                print(
                    f"Eye {field} is a test eye: no trial, test or timing reads it (amendment "
                    "A14). A cache of a few volumes takes the eyes 6001 to 6006 and tube fields."
                )
                return 2
            rows.append({"set": "few", "family": family, "field": int(field), "q": int(q)})
    else:
        rows = places.needed_volumes()
    lacking = sorted({row["family"] for row in rows} - set(volumes.FAMILIES))
    if lacking:
        print(
            f"The volume maker has no family {lacking} (addendum 1, E.1: the scans of arm R0 "
            "without tails): nothing is made before it has."
        )
        return 2
    maker = volumes.maker_digest()
    if maker != places.maker_digest():
        print(
            "The maker's digest of itself is not the one the harness forms: nothing is made."
        )
        return 2
    not_named = places.addenda_the_table_does_not_name()
    if not_named and not few:
        print(
            f"The maker's table does not name {not_named}: the table names every addendum in "
            "force before the cache is made (its digest is in every volume)."
        )
        return 2
    root.mkdir(parents=True, exist_ok=True)
    if places.free_gb(root) < places.LEAST_FREE_GB_TO_WRITE:
        print(
            f"{places.free_gb(root):.2f} GB are free; {places.LEAST_FREE_GB_TO_WRITE} are "
            "asked before a set is written (amendment A15)."
        )
        return 2

    index_path, digests_path = root / "index.csv", root / "digests.json"
    index: dict[str, dict[str, Any]] = {}
    if index_path.exists():
        with open(index_path, newline="") as handle:
            index = {row["file"]: row for row in csv.DictReader(handle)}
    digests = json.loads(digests_path.read_text()) if digests_path.exists() else {}
    files = digests.setdefault("files", {})
    seconds: dict[str, list[float]] = {"first scan of a field": [], "a further scan": []}

    fields = list(dict.fromkeys(row["field"] for row in rows))
    for field in fields:
        of_field = [row for row in rows if row["field"] == field]
        wanted = []
        for row in of_field:
            path = places.volume_path(field, row["family"], row["q"], root)
            name = str(path.relative_to(root))
            held = index.get(name)
            if (
                held
                and path.exists()
                and held.get("maker_sha256") == maker["maker_sha256"]
                and places.sha256_of(path) == held["sha256"]
            ):
                continue
            wanted.append((row, path, name))
        truth_file = places.truth_path(field, root)
        truth_name = str(truth_file.relative_to(root))
        truth_held = truth_file.exists() and files.get(truth_name) == places.sha256_of(
            truth_file
        )
        if not wanted and truth_held:
            continue
        if places.free_gb(root) < places.LEAST_FREE_GB_BEFORE_A_JOB:
            print(
                f"Stopped before field {field}: {places.free_gb(root):.2f} GB are free, "
                f"{places.LEAST_FREE_GB_BEFORE_A_JOB} are asked (amendment A15). What is "
                "made is in the index; the same command goes on from there."
            )
            return 3
        if places.is_tube_field(field):
            make_tube_field(field, root, log)
            for ending in ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json"):
                path = Path(str(places.network_prefix(field, root)) + ending)
                files[str(path.relative_to(root))] = places.sha256_of(path)
            for name in ("table.csv.gz", "groups.json"):
                files["tubes/" + name] = places.sha256_of(root / "tubes" / name)
        eye = volumes.open_eye(places.network_prefix(field, root), field)
        if not truth_held:
            began = time.time()
            truth = joined.truth_of(eye)
            files[truth_name] = write_truth(truth, truth_file, volumes.npz_bytes)
            class_voxels = int((truth["klass"] > 0).sum())
            log(
                f"field {field}: truth in {time.time() - began:.1f} s, {class_voxels} class "
                f"voxels, {truth_file.stat().st_size} bytes"
            )
        for number, (row, path, name) in enumerate(wanted):
            picture = (
                None
                if places.is_tube_field(field)
                else places.picture_path(field, row["q"], root)
            )
            need_picture = picture is not None and not picture.exists()
            made = volumes.scan(eye, row["family"], row["q"], with_chain=need_picture)
            path.parent.mkdir(parents=True, exist_ok=True)
            digest = volumes.save(made, path)
            if need_picture and picture is not None:
                picture.parent.mkdir(parents=True, exist_ok=True)
                image = np.asarray(made.chain["images"]["all"])
                if image.dtype != np.uint8 or image.shape != (places.A_SCANS, places.A_SCANS):
                    raise ValueError(
                        f"The picture of the slab 'all' is {image.dtype} {image.shape}."
                    )
                np.save(picture, image)
                files[str(picture.relative_to(root))] = places.sha256_of(picture)
            index[name] = {
                "set": row["set"],
                "family": row["family"],
                "field": field,
                "q": row["q"],
                "file": name,
                "sha256": digest,
                "bytes": path.stat().st_size,
                **physics_row(made.physics),
            }
            files[name] = digest
            seconds["a further scan" if number else "first scan of a field"].append(
                made.seconds
            )
            log(
                f"field {field} {row['family']} q{row['q']}: {made.seconds} s, {path.stat().st_size} bytes"
            )
        del eye
        with open(index_path, "w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=INDEX_COLUMNS, lineterminator="\n")
            writer.writeheader()
            for name in sorted(index):
                writer.writerow({key: index[name].get(key, "") for key in INDEX_COLUMNS})
        digests.update(
            {
                "what": "SHA-256 of every file of this cache of experiment 3D-1",
                "few_volumes_only": few,
                "protocol_sha256": places.sha256_of(places.PROTOCOL),
                "addenda_in_force": places.addenda_in_force(),
                "families_table_sha256": volumes.table_digest(),
                "maker": maker,
                "written": places.utc(),
            }
        )
        digests_path.write_text(json.dumps(digests, indent=1, sort_keys=True))

    weight = sum(path.stat().st_size for path in root.rglob("*") if path.is_file())
    log(
        f"done: {len(index)} volumes in the index, {weight / 1e6:.1f} MB under {root}; "
        + "; ".join(
            f"{name}: median {np.median(values):.1f} s of {len(values)}"
            for name, values in seconds.items()
            if values
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
