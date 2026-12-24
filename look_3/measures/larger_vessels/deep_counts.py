"""The counts that parted the upper layers, on deep pictures: python deep_counts.py KIND=PIC,PIC ..."""
import sys, warnings; warnings.filterwarnings("ignore")
sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from outline import G
import threads5, neighbours2, long_lines, betti
def rows(raw):
    t=threads5.threads(raw); nb=np.array(neighbours2.fine(raw)).reshape(-1,3); l=long_lines.of_picture(raw); b=betti.of_picture(raw)
    o={"along at 30 40 50 60 80 100":t[:6] if len(t)>=10 else t, "followed 50 80 %, um":[100*t[9],100*t[10]] if len(t)>10 else [np.nan], "parallel 30..50":nb[4:9,1], "steep 30..50":nb[4:9,2], "long lines":l, "pieces, holes":b}
    return {k:np.array(v,float) for k,v in o.items()}
K={}
for g in sys.argv[1:]: n,f=g.split("=",1); K[n]=[rows(G(p)) for p in f.split(",")]
first=next(iter(K.values()))
for r in first[0]:
    print(r)
    for n,v in K.items(): a=np.array([q[r] for q in v]); print("  ",n.ljust(8),np.array2string(np.nanmean(a,0),precision=3,suppress_small=True,max_line_width=230)); print("      sd  ",np.array2string(np.nanstd(a,0,ddof=1),precision=3,suppress_small=True,max_line_width=230))
