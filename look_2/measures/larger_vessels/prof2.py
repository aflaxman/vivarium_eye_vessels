import sys, cProfile, pstats
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
import numpy as np
from PIL import Image
from numbers14 import numbers14
q = np.asarray(Image.open("/dev/shm/look2/c14/as_pushed_2004.png").convert("L")); numbers14(q, "z"); p = cProfile.Profile(); p.enable(); numbers14(q, "z"); p.disable(); s = pstats.Stats(p); s.sort_stats("cumulative").print_stats(45)
