import sys,glob,os,numpy as np
W='/dev/shm/d/hunt/work_ground/'
def read(f): return np.array([float(l.split()[1]) for l in open(f)])
def auc(r,m):
    r=r[np.isfinite(r)];m=m[np.isfinite(m)]; d=m[:,None]-r[None]; return ((d>0).sum()+.5*(d==0).sum())/d.size
for half in sys.argv[1:]:
    for f in sorted(glob.glob(W+half+'_real_n*.txt')):
        r=read(f);m=read(f.replace('_real_','_made_')); n=os.path.basename(f)[len(half)+6:-4]
        print(f'{half:7s}{n:28s} real {np.nanmean(r):8.4f} sd {np.nanstd(r,ddof=1):7.4f} (n {np.isfinite(r).sum()})  made {np.nanmean(m):8.4f} sd {np.nanstd(m,ddof=1):7.4f} (n {np.isfinite(m).sum()})  AUC {auc(r,m):.3f}  [first 12 made {auc(r,m[:12]):.2f}, last 12 {auc(r,m[12:]):.2f}]')
