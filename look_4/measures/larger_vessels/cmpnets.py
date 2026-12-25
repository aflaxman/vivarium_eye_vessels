import pickle,sys,numpy as np,warnings; warnings.filterwarnings("ignore")
for e in ("2001","2005","6001"):
    A,B=[pickle.load(open(f"{p}{e}.pkl","rb")) for p in ("lay1/Ob_","q4x/Q4_")]
    for n,(nd,sg,m,_) in (("Ob",A),("Q4",B)):
        g=sg.copy(); L=np.hypot(nd.x.to_numpy()[g.a]-nd.x.to_numpy()[g.b],nd.y.to_numpy()[g.a]-nd.y.to_numpy()[g.b]); g["L"]=L; t=g.groupby(["bed","role"]).agg(n=("a","size"),L=("L","sum"),r=("radius","median"),r90=("radius",lambda v:np.percentile(v,90))); t["r"]*=1e3; t["r90"]*=1e3; print(e,n,len(nd),len(sg)); print(t.round(3).T.to_string())
    pa,pb=A[2]["parameters"],B[2]["parameters"]; print({k:(pa.get(k),pb.get(k)) for k in sorted(set(pa)|set(pb)) if pa.get(k)!=pb.get(k)}) if e=="2001" else None
    break
