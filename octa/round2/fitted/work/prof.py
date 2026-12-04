import cProfile, pstats, sys
import assemble as A
from plan import eye_plan
eye_plan(6001)
cProfile.run("A.make(6001, (0.0, 0.0), 3.0, 0.6)", "/tmp/claude-0/prof_fitted.out")
s = pstats.Stats("/tmp/claude-0/prof_fitted.out"); s.sort_stats("cumulative").print_stats(28)
