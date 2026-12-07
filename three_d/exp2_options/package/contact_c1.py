"""The truth of experiment 3D-1's scratch raster for the field of contact_a.py, kept for
a moment so that the package's rule can be held against it (contact_c2.py). The file is
deleted after the comparison.

    PYTHONPATH=<exp1>/src_octa/src nice -n 15 /opt/vev/bin/python -B contact_c1.py VOLUMES_DIR PREFIX OUT_NPZ
"""

from __future__ import annotations

import sys

import numpy as np


def main(volumes_dir: str, prefix: str, out: str) -> None:
    sys.path.insert(0, volumes_dir)
    import joined
    import volumes

    eye = volumes.open_eye(prefix, field=2001)
    truth = joined.truth_of(eye)
    np.savez_compressed(
        out,
        klass=truth["klass"],
        lumen=truth["lumen"].astype(np.float32),
        calibre_um=truth["calibre_um"],
        bed=truth["bed"],
    )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
