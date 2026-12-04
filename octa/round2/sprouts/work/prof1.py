import cProfile, pstats, sys
import assemble as A
from plan import eye_plan
eye_plan(6001)
pr = cProfile.Profile()
pr.enable()
res = A.make(6001, (0.0, 0.0), 3.0, 0.4)
pr.disable()
st = pstats.Stats(pr).strip_dirs()
st.sort_stats("cumulative").print_stats(45)
