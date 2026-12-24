"""disc_of.py SEED ...: where the nerve head of an eye lies and how wide it is."""

import sys

from common import eye

for seed in map(int, sys.argv[1:]):
    anat = eye(seed)[0]["anat"]
    print(seed, *(repr(float(v)) for v in anat["disc"]), repr(float(anat["disc_radius"])))
