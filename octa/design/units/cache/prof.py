import cProfile, pstats
import field as F
from plan import eye_plan
eye_plan(2001)
pr = cProfile.Profile(); pr.enable()
F.build(2001, (0.0, 0.0), 3.0, 0.6)
pr.disable()
st = pstats.Stats(pr); st.strip_dirs().sort_stats("cumulative").print_stats(26)
