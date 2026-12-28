"""How long the crowns are together (mm), by the spread of their strength; 400 crowns grown alone."""
import sys, dataclasses, numpy as np
from vivarium_eye_vessels.retina import crowns, tissue
n=400; names=tissue.hash_u64(tissue.seed_key(1), np.uint64(777), np.arange(n), any_stream=True); x=2.0*np.arange(n); y=np.zeros(n)
for unequal in (0.8,1.2):
    for long in (0.16,0.22):
        r=dataclasses.replace(crowns.Rule(), unequal=unequal, long=long)
        g=crowns.grow(names,x,y,lambda a,b: np.ones(np.shape(a),bool),0.0065,r)
        p=np.asarray(g.parent); gx=np.asarray(g.x); gy=np.asarray(g.y); onto=np.where(p>=0,p,np.arange(len(p))); root=onto.copy()
        while True:
            nx=root[root]
            if (nx==root).all(): break
            root=nx
        l=np.where(p>=0,np.hypot(gx-gx[onto],gy-gy[onto]),0.0); feet=np.flatnonzero(p<0); t=np.bincount(root,weights=l,minlength=len(p))[feet]
        print(unequal,long,"mm of a crown, percentiles 5 10 25 50 75 90 95:",np.round(np.percentile(t,(5,10,25,50,75,90,95)),2))
