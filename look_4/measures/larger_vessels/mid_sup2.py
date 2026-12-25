"""The same after the greys of the kits: every picture brought to the greys of the reference outside its dark centre"""
import sys; sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"]
import numpy as np
from mid_sup import row, g, N, mid
from greys2 import at_the_tissue
from PIL import Image
raw=lambda f: np.asarray(Image.open(f).convert("L"))
ref=raw(N+"controls_19/terheyden.png")
fam={"published":[N+"look10_reader_kit/real/real_1.png",N+"look10_reader_kit/real/real_2.png",N+"controls_19/terheyden.png",N+"controls_19/zheng.png"]}
for a in sys.argv[1:]:
    n,p,e=a.split(":"); fam[n]=[p.replace("*",x) for x in e.split(",")]
print(f"{'':14s}  area mm2   mean    sd    95 %   black   c1    c2    c3")
for n,fs in fam.items():
    R=np.array([row(at_the_tissue(raw(f),ref).astype(float)/255) for f in fs])
    for t,f in (("least",np.min),("mean",np.mean),("most",np.max)): print(f"{n:10s}{t:6s}"+" ".join(f"{x:7.3f}" for x in f(R,0)))
    if n=="published" or len(fs)<5: print(np.round(R,3))
