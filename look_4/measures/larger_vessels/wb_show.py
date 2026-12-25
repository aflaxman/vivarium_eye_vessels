import json,glob,numpy as np,sys
R={}
for f in glob.glob("/dev/shm/look2/"+(sys.argv[1] if len(sys.argv)>1 else "wb_*.jsonl")):
    for l in open(f): h,e,a,b=json.loads(l); R.setdefault(h,{})[e]=(a,b)
base=R["as it is"]
print("version            change at 10 20 30 50 um |   goes on 30 50 80 120 200 um | followed median um by class (20-50,50-80,80-95,95+) | share>=300um")
for h,v in R.items():
    A=np.mean([v[e][0] for e in v],0); B=np.mean([v[e][1] for e in v],0); print(h.ljust(18)," ".join(f"{x:.3f}" for x in A[:4]),"|"," ".join(f"{x:.3f}" for x in A[7:12]),"|"," ".join(f"{B[i]:4.0f}" for i in (0,6,12,18)),"|"," ".join(f"{B[i+2]:.2f}" for i in (0,6,12,18)))
print("published          0.481 1.211 1.660 1.937 | 0.839 0.748 0.640 0.531 0.377 |  285  392  445  475 | 0.49 0.63 0.73 0.79")
