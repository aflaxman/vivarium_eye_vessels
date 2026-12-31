import importlib,sys; from base import *
R=[path('real',n) for n in range(1,35)]; M=[path('made',n) for n in range(1,25)]; F=[f'fix/{n:02d}_deep.png' for n in range(1,25)]; S=[f'spoil/{n:02d}_deep.png' for n in range(1,35)]
for nm in sys.argv[1:]:
    f=importlib.import_module(nm).number; r,m,x,s=[np.array([f(load(p)) for p in q]) for q in (R,M,F,S)]
    print(f'{nm:20s} real {np.nanmean(r):.3f}  made {np.nanmean(m):.3f}  made with the mean power of the real ones {np.nanmean(x):.3f} AUC {auc(r,x):.3f} | share of the gap closed {(np.nanmean(m)-np.nanmean(x))/(np.nanmean(m)-np.nanmean(r)):.2f} | real with the mean power of the made ones {np.nanmean(s):.3f}: share of the gap opened {(np.nanmean(s)-np.nanmean(r))/(np.nanmean(m)-np.nanmean(r)):.2f}',flush=True)
