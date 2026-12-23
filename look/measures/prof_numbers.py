import sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import cProfile, pstats
from numbers3 import numbers3, more
from numbers2 import numbers2
from uneven import grey, reference
raw = grey("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/t2_2006.png")
for f in (numbers2, more):
    t=time.time(); f(raw, reference); print(f.__name__, round(time.time()-t,2))
    t=time.time(); f(raw, reference); print(f.__name__, round(time.time()-t,2))
