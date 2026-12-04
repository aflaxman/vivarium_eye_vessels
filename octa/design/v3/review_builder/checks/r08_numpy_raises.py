"""Does the pattern's code compute when numpy raises on floating-point events, as it does in a simulation
(Vivarium sets numpy to raise for the whole process)? One small field of the prototype, built twice: as it is,
and with numpy.seterr(all="raise"). Nothing is written; the eye is read from the cache."""
import sys
import time
import traceback
from pathlib import Path

import numpy as np

import grow

grow.CACHE = Path(sys.argv[1])
import assemble as A  # noqa: E402

start = time.time()
plain = A.make(6001, (0.6, -0.4), 0.5, 0.4)
print(f"as it is: {len(plain['nodes'])} nodes, {len(plain['segments'])} pieces, {time.time() - start:.1f} s")
np.seterr(all="raise")
start = time.time()
try:
    strict = A.make(6001, (0.6, -0.4), 0.5, 0.4)
    same = plain["nodes"].equals(strict["nodes"]) and plain["segments"].drop(columns=["flow", "speed"]).equals(strict["segments"].drop(columns=["flow", "speed"]))
    print(f"with numpy raising: built, {time.time() - start:.1f} s; the same tables: {same}")
except FloatingPointError as error:
    tb = traceback.extract_tb(sys.exc_info()[2])
    where = [f"{Path(frame.filename).name}:{frame.lineno} in {frame.name}" for frame in tb if "proto" in frame.filename]
    print("with numpy raising: FloatingPointError:", error)
    print("   raised at:", " <- ".join(reversed(where[-4:])))
