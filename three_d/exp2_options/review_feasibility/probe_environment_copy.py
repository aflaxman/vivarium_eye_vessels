"""Whether numpy computes here as it did where the prototype's networks were made.

Reads `retina/tissue.py` of the capillary worktree by its path (it imports nothing of the
package) and computes the probe of `tests/reference/sources.py`, `environment()`, by the
same arithmetic. Writes nothing but what it prints. Grows no eye and runs no generator.
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np

SCRATCH = Path(__file__).resolve().parents[3]
TISSUE = SCRATCH / "wt" / "port_base" / "src" / "vivarium_eye_vessels" / "retina" / "tissue.py"
RECORDED = "0bd97386fda32fdb3d68f83b52cef665292455ad9a0e70902412f279fecee606"
PROBE_EYE, PROBE_STREAM, PROBE_LENGTHS, PROBE_WAVES, PROBE_COMPONENTS = 6001, 51020, (0.4, 1.0), 24, 6


def main() -> None:
    spec = importlib.util.spec_from_file_location("tissue_of_the_port", TISSUE)
    tissue = importlib.util.module_from_spec(spec)
    sys.modules["tissue_of_the_port"] = tissue
    spec.loader.exec_module(tissue)
    key = tissue.seed_key(PROBE_EYE)
    shortest, longest = PROBE_LENGTHS
    number = np.arange(PROBE_WAVES, dtype=np.int64)
    digest = hashlib.sha256()
    for component in range(PROBE_COMPONENTS):
        share = tissue.hash01(key, PROBE_STREAM, component, number, 0, any_stream=True)
        turn = tissue.hash01(key, PROBE_STREAM, component, number, 1, any_stream=True)
        length = np.exp(np.log(shortest) + (np.log(longest) - np.log(shortest)) * share)
        angle = 2 * np.pi * turn
        for along in (np.cos(angle), np.sin(angle)):
            digest.update((2 * np.pi / length * along).astype("<f8").tobytes())
    here = digest.hexdigest()
    print("numpy", np.__version__)
    print("probe here    ", here)
    print("probe recorded", RECORDED)
    print("in the reference environment:", here == RECORDED)


if __name__ == "__main__":
    main()
