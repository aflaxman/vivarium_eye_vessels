"""grow_eyes.py: the eleven eyes that may be grown, kept for the other scripts."""
import time

from common import EYES, KEEP, eye

for seed in EYES:
    begin = time.time()
    state, table = eye(seed)
    print(seed, len(table), f"{time.time() - begin:.1f} s", f"{(KEEP / f'eye_{seed}.pkl').stat().st_size / 1e6:.1f} MB", flush=True)
