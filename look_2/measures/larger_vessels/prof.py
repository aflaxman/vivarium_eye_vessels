import sys, cProfile, pstats
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from numbers14 import *
pic = grey("/dev/shm/look2/s21/0_0.png"); numbers14(pic, "pp")
p = cProfile.Profile(); p.enable(); numbers14(pic, "pp"); p.disable(); s = pstats.Stats(p); s.sort_stats("cumulative").print_stats(38)
