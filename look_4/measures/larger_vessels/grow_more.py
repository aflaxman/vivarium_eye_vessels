import sys, os, pickle, time
sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"]
from vivarium_eye_vessels.retina import plexus
for e in map(int, sys.argv[1].split(",")):
    f=f"/dev/shm/look2/eyes/eye_{e}.pkl"
    if os.path.exists(f): continue
    t=time.time(); s=plexus.run(e); pickle.dump(s,open(f,"wb")); print(e,round(time.time()-t,1),"s",flush=True)
