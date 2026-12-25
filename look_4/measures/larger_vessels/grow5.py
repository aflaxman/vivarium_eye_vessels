import os, sys, time
os.environ["LOOK2_SRC"]="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"; sys.path[:0]=["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p",os.environ["LOOK2_SRC"]]
from check14 import any_eye
for e in sys.argv[1].split(","): t=time.time(); s,n=any_eye(e); print(e,len(n),round(time.time()-t,1),"s",flush=True)
