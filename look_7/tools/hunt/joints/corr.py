import json; from base import *
R={}
for f in ('r4','r5','r7','r9','r12','r13'):
    for k,v in json.load(open(f+'.json')).items(): R.setdefault(k,{}).update({f+':'+q:w for q,w in v.items()})
ks=['r9:s0.7q34_joints','r9:k0.7_free_16-99','r7:s1.0q35_cells','r4:s0.8_par70','r5:s1.2_cross60_rel','r5:s1.7_h_over_v','r12:t_ac_42','r12:mid_ac_33']
print('            '+' '.join(f'{k[3:17]:>14s}' for k in ks))
for a in ks:
    row=[]
    for b in ks:
        c=[]
        for kind in ('real','made'):
            u=np.array([R[x].get(a,np.nan) for x in R if x[:4]==kind],float); v=np.array([R[x].get(b,np.nan) for x in R if x[:4]==kind],float); m=np.isfinite(u)&np.isfinite(v); c.append(np.corrcoef(u[m],v[m])[0,1])
        row.append(f'{c[0]:+.2f}/{c[1]:+.2f}')
    print(f'{a[3:]:22s}'+' '.join(f'{r:>14s}' for r in row))
