import numpy as np
from vivarium_eye_vessels.retina import tissue
from scipy import ndimage as nd
d=np.array([0,50,100,150,200,300,400,600])*1e-3
s=300/4.4*1e-3; print("trial 300:",np.round(np.exp(-d**2/(4*s**2)),2)); s=450/4.4*1e-3; print("trial 450:",np.round(np.exp(-d**2/(4*s**2)),2))
def acf(lengths,keys=60):
    g=np.random.default_rng(1); P=g.uniform(-2,2,(4000,2)); th=g.uniform(0,2*np.pi,4000); u=np.c_[np.cos(th),np.sin(th)]; out=np.zeros(len(d))
    for k in range(keys):
        w=tissue.waves(tissue.seed_key(1000+k),tissue.STREAMS["patch"],lengths,component=4); a=tissue.noise(P,w); out+=[np.mean(a*tissue.noise(P+u*x,w)) for x in d]
    return out/keys
for L in ((.3,.8),(.3,1.2),(.35,1.0),(.4,1.2),(.4,1.6),(.3,2.0),(.6,1.6)): print(L,np.round(acf(L),2))
