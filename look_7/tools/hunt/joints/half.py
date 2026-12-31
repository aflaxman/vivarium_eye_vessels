import subprocess,sys,json; from base import *
h=int(sys.argv[1]); names=sys.argv[2:]
r,m=((range(1,35),range(1,25)),(range(35,69),range(25,49)))[h-1]
for n in names:
    ps=[path('real',i) for i in r]+[path('made',i) for i in m]
    out=subprocess.run([sys.executable,'-B',n+'.py']+ps,capture_output=True,text=True); 
    if out.returncode: print(n,out.stderr[-600:]); continue
    v=[float(l.split()[-1]) for l in out.stdout.strip().splitlines()]; a,b=np.array(v[:len(r)]),np.array(v[len(r):]); open(f'half{h}_{n}.txt','w').write(out.stdout)
    print(f'{n:22s} real {np.nanmean(a):8.4f} +- {np.nanstd(a):7.4f} made {np.nanmean(b):8.4f} +- {np.nanstd(b):7.4f} AUC {auc(a,b):.3f}  made first 12 {auc(a,b[:12]):.3f} last 12 {auc(a,b[12:]):.3f}  n {np.isfinite(a).sum()} {np.isfinite(b).sum()}',flush=True)
