"""The slope of the fine structure of the deep picture on that of the upper one within 0.1 mm outside the rim, and the size of the dark centre of either picture: python cut_numbers.py FOLDER ..."""
import sys,glob,warnings; warnings.filterwarnings("ignore"); A=sys.argv[1:]; sys.argv=["lab4.py"]; sys.path[:0]=["/dev/shm/look2"]
import numpy as np
from lab4 import asked, PAIRS, get, DIST
from lean import middle
def one(s,d):
    r=asked(s,d); K=np.asarray(r["slopes"]).reshape(2,-1); k=list(DIST).index((0,100)); a=lambda p:(lambda m,um:float(m.sum()*(um/1000)**2))(*middle(np.asarray(p,float)/255.)); return [K[0,k],K[1,k],a(s),a(d)]
P=np.array([one(get(a),get(b)) for a,b in PAIRS.values()]); print("published slopes",P[:,0].round(2),P[:,1].round(2),"upper mm2",P[:,2].round(2),"deep mm2",P[:,3].round(2),"means",P.mean(0).round(3))
for f in A:
    M=np.array([one(get(p.replace("_deep.png",".png")),get(p)) for p in sorted(glob.glob(f+"/pk_*_deep.png")) if "export" not in p]); print(f,len(M),"slopes",M[:,0].round(2),M[:,1].round(2),"upper",M[:,2].round(2),"deep",M[:,3].round(2),"means",M.mean(0).round(3))
