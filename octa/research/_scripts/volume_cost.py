"""Time and peak memory of network.to_volume for one block, in a fresh process.

Usage: volume_cost.py SEED NX NY NZ X0 X1 Y0 Y1 Z0 Z1 [SAMPLES_PER_VOXEL]
Prints one JSON line.
"""

import json
import resource
import sys
import time

import numpy as np

import common as c
from vivarium_eye_vessels.retina import network


def main() -> None:
    seed = int(sys.argv[1])
    shape = tuple(int(v) for v in sys.argv[2:5])
    x0, x1, y0, y1, z0, z1 = (float(v) for v in sys.argv[5:11])
    samples = float(sys.argv[11]) if len(sys.argv) > 11 else 3.0
    _, nodes = c.load(seed)
    before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    t0 = time.perf_counter()
    volume = network.to_volume(nodes, shape, ((x0, x1), (y0, y1), (z0, z1)), samples)
    took = time.perf_counter() - t0
    after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    voxel_um = [1000 * (x1 - x0) / shape[0], 1000 * (y1 - y0) / shape[1], 1000 * (z1 - z0) / shape[2]]
    print(
        json.dumps(
            {
                "seed": seed,
                "shape": list(shape),
                "extent_mm": [[x0, x1], [y0, y1], [z0, z1]],
                "voxel_um": voxel_um,
                "samples_per_voxel": samples,
                "seconds": took,
                "rss_before_mb": before,
                "rss_peak_mb": after,
                "volume_mb": volume.nbytes / 2**20,
                "lumen_mm3": float(volume.sum() * np.prod(voxel_um) * 1e-9),
                "voxels_with_lumen": int((volume > 0).sum()),
                "slices_with_lumen": int((volume.sum(axis=(0, 1, 2)) > 0).sum()),
            }
        )
    )


if __name__ == "__main__":
    main()
