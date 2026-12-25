"""runs_now.py for any files: python runs_of.py NAME=PATTERN ..."""
import sys, glob, warnings; warnings.filterwarnings("ignore"); sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from runs_now import row, get, C
if __name__=="__main__":
  s=lambda r: " | ".join(f"{r[j]:4.0f} "+" ".join(f"{v:5.2f}" for v in r[j+1:j+4]) for j in (0,4,8,12))+" | "+" ".join(f"{v:5.3f}" for v in r[16:])
  print(" "*18+"runs of 30-60 um: a mm2, mean, sd between, sd within | 60-100 | 100-160 | 160+ | beside its neighbours sd, length and brightness")
  P=np.array([row(get(C+f"/controls_deep/{n}.png")) for n in ("sacconi","singer","terheyden","zheng")]); print("published".ljust(18)+s(P.mean(0))); print("  sd".ljust(18)+s(P.std(0,ddof=1)))
  for a in sys.argv[1:]: n,p=a.split("="); print(n.ljust(18)+s(np.array([row(get(f)) for f in sorted(glob.glob(p))]).mean(0)))
