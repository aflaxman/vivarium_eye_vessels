"""The upper pictures of folders against the five published ones by numbers14 and by the spectrum: python up_check.py NAME=FOLDER ..."""
import sys, os, glob; L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,"/dev/shm/look2"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
from PIL import Image
from numbers14 import numbers14, targets_14
import psd
from haze_where import get
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
PUB=[C+"/look10_reader_kit/real/real_1.png",C+"/look10_reader_kit/real/real_2.png",C+"/controls_19/terheyden.png",C+"/controls_19/zheng.png",C+"/controls_19/kawai_panel_a.png"]
m,d,G=targets_14(); S=np.array([psd.row(np.asarray(Image.open(p).convert("L").resize((300,300),Image.BICUBIC) if Image.open(p).size!=(300,300) else Image.open(p).convert("L"),float)) for p in PUB[:4]]); sm,sd=S.mean(0),np.maximum(S.std(0,ddof=1),.05*S.mean(0)+.001)
R={}
for a in sys.argv[1:]:
    n,f=a.split("="); F=sorted(glob.glob(f+"/pk_???.png")); v=[numbers14(np.asarray(Image.open(p).convert("L")),n) for p in F]; q=np.array([psd.row(get(p)) for p in F]); R[n]={g:(np.nanmean([x[g] for x in v],0)-m[g])/d[g] for g in G}; z=(q.mean(0)-sm)/sd
    for i,w in enumerate(("field","middle")):
        for j,h in ((1,"rows"),(2,"cols")): R[n][f"spec {w} {h}"]=z[i,j,:9]
print("group".ljust(20),*[k.rjust(8) for k in R],"  (root mean square of z)")
for g in next(iter(R.values())): print(g.ljust(20),*[f"{np.sqrt(np.nanmean(np.clip(x[g],-4,4)**2)):8.2f}" for x in R.values()])
print("all of numbers14".ljust(20),*[f"{np.sqrt(np.nanmean(np.concatenate([np.clip(x[g],-4,4) for g in G])**2)):8.2f}" for x in R.values()])
print("all of the spectrum".ljust(20),*[f"{np.sqrt(np.nanmean(np.concatenate([np.clip(v,-4,4) for g,v in x.items() if g.startswith('spec')])**2)):8.2f}" for x in R.values()])
