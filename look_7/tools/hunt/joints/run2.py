import sys,time,json,importlib; from base import *
mod=importlib.import_module(sys.argv[1]); pats=sys.argv[2].split(',')
A={'real':[path('real',n) for n in range(1,35)],'made':[path('made',n) for n in range(1,25)],'fix':[f'fix/{n:02d}_deep.png' for n in range(1,25)],'spoil':[f'spoil/{n:02d}_deep.png' for n in range(1,35)]}
want=sys.argv[3].split(',') if len(sys.argv)>3 else list(A)
R={k:[mod.numbers(p) for p in A[k]] for k in want}
for k in R['real'][0]:
    if any(p in k for p in pats):
        g={q:[r[k] for r in R[q]] for q in R}; print(f'{k:28s}'+' '.join(f'{q} {np.nanmean(v):8.3f}+-{np.nanstd(v):6.3f}' for q,v in g.items()),' AUC(made) %.3f'%auc(g['real'],g['made']),*( ['AUC(fix) %.3f'%auc(g['real'],g['fix'])] if 'fix' in g else []),*( ['AUC(spoil v real) %.3f'%auc(g['real'],g['spoil'])] if 'spoil' in g else []))
