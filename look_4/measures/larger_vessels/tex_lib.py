"""The features of tex_now.py of a picture, kept by the picture's content; and the distance of a version from the four prints with a fixed spread (that between eyes, from the prints and thirteen eyes of the package)."""
import sys,os,hashlib,json; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from concurrent.futures import ProcessPoolExecutor
K="/dev/shm/look2/tex_kept"; os.makedirs(K,exist_ok=True); C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
REAL=[C+f"/controls_deep/{q}.png" for q in ("sacconi","singer","terheyden","zheng")]
def one(p):
    h=hashlib.sha1(open(p,"rb").read()).hexdigest()[:16]; f=f"{K}/{h}.json"
    if os.path.exists(f): return json.load(open(f))
    from tex_now import feats, get
    v=feats(get(p)); json.dump(v,open(f+f".{os.getpid()}","w")); os.replace(f+f".{os.getpid()}",f); return v
def many(paths,workers=3):
    with ProcessPoolExecutor(workers) as pool: return list(pool.map(one,paths,chunksize=1))
def spread():
    r=many(REAL); p=many([f"/dev/shm/look2/pk2/pk_{e}_deep.png" for e in (2001,2005,6001,127,168,169,170,171,172,173,174,175,176)]); N=list(r[0]); R=np.array([[v[n] for n in N] for v in r]); S=np.array([[v[n] for n in N] for v in p]); s=np.sqrt((R.var(0,ddof=1)*3+S.var(0,ddof=1)*12)/15); return N,R.mean(0),s
def distances(versions,eyes=(2001,2005,6001),clip=4.):
    N,mr,s=spread(); out={}
    flat=[p.replace("*",str(e)) for p in versions.values() for e in eyes]; F=many(flat); k=len(eyes)
    for i,v in enumerate(versions): X=np.array([[f[n] for n in N] for f in F[i*k:(i+1)*k]]).mean(0); out[v]=(X-mr)/s
    return N,out
