"""Keep the landmarks (state["anat"]) of the judged eyes, which the layer model of the design
'growth' needs. The judge's own file: grown here with the package."""
from __future__ import annotations

import pickle
import sys

from paths import WORK
from vivarium_eye_vessels.retina import plexus

for seed in [int(s) for s in sys.argv[1:]] or [2001, 57]:
    target = WORK / "eyes" / f"eye{seed}_anat.pkl"
    if target.exists():
        continue
    state = plexus.run(seed)
    with open(target, "wb") as handle:
        pickle.dump(state["anat"], handle)
    print(seed, "anat kept")
