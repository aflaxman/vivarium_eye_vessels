"""Is what is stored of one eye and design what the code gives again? (Written after the restart of the
session, to check the eyes whose files were written just before the cut; it also shows that a network
that was deleted can be built again from its record, which a later form relies on.)

    /opt/vev/bin/python -I -B verify_eye.py DESIGN SEED [--forms loss,all]

1. The network is built again from the recipe of its record (py.sh build_network.py) and the checksum of
   what the renderer reads of it is compared with the checksum in the record of the first build.
2. render_sets.render_eye is run with its writers replaced by comparers: every picture, every label, the
   kept arrays and the label fractions of the record are compared with what is stored. Nothing is written
   into a set.
3. The network is deleted again.

Writes work/logs/verify_DESIGN_SEED.json; exit code = number of things that differ.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import common as c  # noqa: E402

NETWORK_SUFFIXES = ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz")


def main() -> int:
    design, seed = sys.argv[1], int(sys.argv[2])
    forms = tuple(sys.argv[sys.argv.index("--forms") + 1].split(",")) if "--forms" in sys.argv else c.FORMS
    out: dict = {"design": design, "seed": seed, "forms": list(forms), "differences": []}
    differences: list = out["differences"]

    record_path = c.RECORDS / f"net_{design}_{seed}.json"
    before = json.loads(record_path.read_text())
    prefix = c.network_prefix(design, seed)
    kept_aside = record_path.with_name(record_path.name + ".first_build")
    record_path.rename(kept_aside)  # so that the build stage builds
    try:
        done = subprocess.run([str(HERE / "py.sh"), "build_network.py", design, str(seed)], capture_output=True, text=True, cwd=str(HERE))
        if done.returncode != 0:
            raise SystemExit(f"the build failed: {done.stderr[-2000:]}")
        again = json.loads(record_path.read_text())
    finally:
        if kept_aside.exists():
            kept_aside.replace(record_path)  # the record of the first build stays the record
    same_network = again["content_sha256"] == before["content_sha256"]
    out["network"] = dict(content_sha256_first=before["content_sha256"], content_sha256_again=again["content_sha256"], same=same_network,
                          segments_first=before["segments"], segments_again=again["segments"], eye_from_cache_again=again["eye_from_cache"],
                          prototype_files_same=again["prototype_files_sha256"] == before["prototype_files_sha256"])
    if not same_network:
        differences.append("the network built again is not the network of the record")
    c.say("network built again:", "the same" if same_network else "DIFFERENT", again["segments"], "segments")

    import render_sets as rs

    counts = dict(pictures_and_labels=0, kept_arrays=0, records=0)

    def compare_png(path: Path, array: np.ndarray) -> None:
        if array.dtype == bool:
            array = array.astype(np.uint8) * 255
        counts["pictures_and_labels"] += 1
        if not path.exists():
            differences.append(f"{path.relative_to(c.HOME)}: not stored")
            return
        stored = c.read_png(path)
        if stored.shape != array.shape or stored.dtype != array.dtype or not np.array_equal(stored, array):
            differences.append(f"{path.relative_to(c.HOME)}: {int((stored != array).sum()) if stored.shape == array.shape else 'another shape'} pixels differ")

    real_exists = Path.exists

    def compare_npz(path: Path, arrays: dict) -> None:
        if not real_exists(path):
            differences.append(f"{path.relative_to(c.HOME)}: not stored")
            return
        with np.load(path) as stored:
            if set(stored.files) != set(arrays):
                differences.append(f"{path.relative_to(c.HOME)}: other arrays")
                return
            for key, value in arrays.items():
                counts["kept_arrays"] += 1
                if not np.array_equal(stored[key], np.asarray(value)):
                    differences.append(f"{path.relative_to(c.HOME)}[{key}] differs")

    def compare_record(path: Path, record: dict) -> None:
        counts["records"] += 1
        stored = json.loads(path.read_text())
        fresh = json.loads(json.dumps(record, default=c._plain))
        for key in ("samples", "fractions", "info", "grey", "code_sha256", "mirrored", "forms_of_the_scene"):
            if stored.get(key) != fresh.get(key):
                differences.append(f"{path.name}: entry {key!r} differs")

    c.save_png = compare_png
    rs.save_npz = compare_npz
    c.write_json = compare_record
    rs.done = lambda design, form, seed: False
    geometry_path = c.KEPT / design / f"e{seed}__geometry.npz"
    Path.exists = lambda self: False if self == geometry_path else real_exists(self)  # so that the kept geometry is compared too
    try:
        rs.render_eye(design, seed, forms)
    finally:
        Path.exists = real_exists
    for suffix in NETWORK_SUFFIXES:
        Path(f"{prefix}{suffix}").unlink(missing_ok=True)
    out["compared"] = counts
    out["number_of_differences"] = len(differences)
    c.say(f"verify {design} {seed}: compared {counts}; differences: {len(differences)}", differences[:5])
    tmp = c.LOGS / f"verify_{design}_{seed}.json.tmp"
    tmp.write_text(json.dumps(out, indent=1) + "\n")
    tmp.replace(c.LOGS / f"verify_{design}_{seed}.json")
    return len(differences)


if __name__ == "__main__":
    sys.exit(main())
