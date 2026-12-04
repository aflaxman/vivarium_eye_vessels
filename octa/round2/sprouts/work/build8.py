"""Build the 3 mm fovea fields of the eight eyes under work/nets/<seed>_<tag> (resumable: skips what is there unless --force)."""
import sys, time, os
import assemble as A
W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/nets/"
tag = sys.argv[1]
seeds = [int(s) for s in sys.argv[2].split(",")] if len(sys.argv) > 2 and not sys.argv[2].startswith("-") else list(range(6001, 6009))
for seed in seeds:
    prefix = W + f"{seed}_{tag}"
    if os.path.exists(prefix + ".json") and "--force" not in sys.argv:
        continue
    t0 = time.time()
    res = A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=prefix)
    print(seed, "seconds", round(time.time() - t0, 1), "segments", len(res["segments"]), flush=True)
