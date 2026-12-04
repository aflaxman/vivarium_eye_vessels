import cProfile, pstats, sys
import assemble as A
import nfl
pr = cProfile.Profile()
orig = nfl.lay
def lay(**k):
    pr.enable(); r = orig(**k); pr.disable(); return r
nfl.lay = lay
import field
A.make(6001, (0.0, 0.0), 3.0, 0.4)
pstats.Stats(pr).sort_stats("cumulative").print_stats(28)
