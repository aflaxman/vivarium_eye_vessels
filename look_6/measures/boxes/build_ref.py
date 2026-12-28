"""One large field with the default halo, as a reference for small ones: build_ref.py SEED X Y SIDE"""
import sys

import fields_of as f

seed, x, y, side = int(sys.argv[1]), *map(float, sys.argv[2:5])
done = f.build(seed, (x, y), side, 1.5, f.eye(seed), f.plan(seed, 1.5))
print(f.name_of(seed, (x, y), side, 1.5), f"{done['seconds']:.0f} s, {done['peak_gb']:.2f} GB, {len(done['net'][1])} pieces", flush=True)
