"""Seconds, peak memory and digests of the scans of one field, one process a call, so that
the peak is that of the scans named and of nothing else.

Usage: measure.py NETWORK FAMILY Q[,Q...] [WITH_TRUTH]

NETWORK is the name of a prototype network (``eye6001_3mm_fovea``). Simulated networks
only, never a test eye; nothing real is read and nothing is trained. One line of JSON is
printed.
"""

from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trial_eyes  # noqa: E402
import volumes  # noqa: E402


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def main(network: str, family: str, scans: list[int], with_truth: bool) -> None:
    started = time.time()
    if any(str(number) in network for number in trial_eyes.TEST_EYES):
        raise ValueError(f"{network} is a test eye: no timing reads it (amendment A14).")
    eye = volumes.open_eye(trial_eyes.NETWORKS / network)
    row = {
        "script": "volumes/measure.py",
        "network": network + " (prototype, scene.legacy_network)",
        "field": eye.field,
        "family": family,
        "seconds_open_eye": round(time.time() - started, 2),
        "peak_mb_after_open": peak_mb(),
        "scans": [],
    }
    for q in scans:
        started = time.time()
        made = volumes.scan(eye, family, q, with_chain=False)
        seconds = round(time.time() - started, 2)
        data = volumes.packed(made)
        row["scans"].append(
            {
                "q": q,
                "instrument_seed": made.physics["instrument_seed"],
                "generator_seed": made.physics["generator_seed"],
                "seconds": seconds,
                "peak_mb_so_far": peak_mb(),
                "file_bytes": len(data),
                "file_sha256": hashlib.sha256(data).hexdigest(),
                "maker_sha256": made.physics["maker_sha256"],
                **volumes.digests(made),
            }
        )
    if with_truth:
        import joined

        started = time.time()
        truth = joined.truth_of(eye)
        row["seconds_truth"] = round(time.time() - started, 2)
        row["class_voxels"] = int((truth["klass"] > 0).sum())
        row["peak_mb_with_truth"] = peak_mb()
    print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main(
        sys.argv[1],
        sys.argv[2],
        [int(v) for v in sys.argv[3].split(",")],
        len(sys.argv) > 4,
    )
