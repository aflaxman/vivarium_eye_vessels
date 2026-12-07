"""The volume maker of experiment 3D-1 on one network, with the instrument that
PYTHONPATH names: the digests of three scans, so that two instruments can be held
against each other. Numbers and digests only.

    PYTHONPATH=<an instrument>/src nice -n 15 /opt/vev/bin/python -B contact_d.py VOLUMES_DIR PREFIX OUT_JSON
"""

from __future__ import annotations

import hashlib
import json
import resource
import sys
import time

import numpy as np


def sha(array: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def main(volumes_dir: str, prefix: str, out: str) -> None:
    sys.path.insert(0, volumes_dir)
    import vivarium_eye_vessels

    found: dict = {
        "instrument_file": vivarium_eye_vessels.__file__,
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    try:
        import volumes

        found["maker_digest"] = volumes.maker_digest()["maker_sha256"]
        clock = time.perf_counter()
        eye = volumes.open_eye(prefix, field=2001)
        found["seconds_open_eye"] = round(time.perf_counter() - clock, 2)
        found["scene_legacy"] = bool(getattr(eye.scene, "legacy", False))
        found["scene_pieces"] = int(eye.scene.counts["segments_in_field"])
        found["scans"] = {}
        for family in ("random", "held", "as_built"):
            clock = time.perf_counter()
            made = volumes.scan(eye, family, 0)
            found["scans"][family] = {
                "seconds": round(time.perf_counter() - clock, 2),
                "volume_sha256": sha(made.volume),
                "flow_sha256": sha(made.flow),
                "tail_sha256": sha(made.tail),
                "noise_sha256": sha(made.noise),
                "shown_sha256": sha(made.shown),
                "tail_label_sha256": sha(made.tail_label),
                "mean_byte": float(made.volume.mean()),
            }
    except Exception as error:  # the contact is the question: say what stopped it
        found["FAILED"] = f"{type(error).__name__}: {error}"[:1500]
    found["peak_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
    found["ended_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(out, "w") as handle:
        json.dump(found, handle, indent=1)
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
