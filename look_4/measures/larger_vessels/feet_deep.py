"""The feet of a network by the rule of the package-to-be: nodes where a venule between beds (role 5) meets a piece of the deep bed: python feet_deep.py PATTERN EYES ; also compares with the feet of the laboratory"""
import sys, pickle, os
import numpy as np
def feet(net):
    nodes,seg,meta,grid=net; A,B=seg["a"].to_numpy(),seg["b"].to_numpy(); role=seg["role"].to_numpy(); bed=seg["bed"].to_numpy(); X=nodes[["x","y","depth"]].to_numpy(float); n=len(X)
    rise=np.zeros(n,bool); rise[A[(role==5)|(role==6)]]=True; rise[B[(role==5)|(role==6)]]=True
    deep=np.zeros(n,bool); k=(bed==3)&(role!=5)&(role!=6); deep[A[k]]=True; deep[B[k]]=True
    f=np.flatnonzero(rise&deep); deg=np.bincount(np.r_[A[k],B[k]],minlength=n)[f]; cx,cy=meta["field"]["centre"]; return (X[f,0]-cx+1.5)*100-.5,(1.5-(X[f,1]-cy))*100-.5,X[f,2]*1000,deg
if __name__=="__main__":
    for e in sys.argv[2].split(","):
        x,y,z,d=feet(pickle.load(open(sys.argv[1].replace("*",e),"rb"))); i=(x>0)&(x<299)&(y>0)&(y<299); near=(x>-20)&(x<319)&(y>-20)&(y<319); q=np.load(f"lab/feet_{e}.npz"); lab=len(q["x"]); same=sum(np.min(np.hypot(q["x"]-a,q["y"]-b))<.5 for a,b in zip(x[i],y[i])); print(e,"feet in the field",i.sum(),"with 200 um around",near.sum(),"arms",np.bincount(d[i])[:12],"depth",np.percentile(z[i],(0,50,100)).round(),"laboratory",lab,"same",same)
