import sys, warnings
warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
from larger import *
for g in sys.argv[1:]:
    n,p=g.split("=",1); m,_,_=middle_of(at_the_tissue(G(p),REF).astype(float)); c=np.array(nd.center_of_mass(m))/m.shape[0]*3000-1500; print(f"{n} {c.round(0)} {np.hypot(*c):.0f} um", end=" | ")
print()
