import json, re, statistics, math
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
base='/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/'
m=json.load(open(base+'harness/runs/makings/making_1.json'))
s=json.load(open(base+'harness/runs/scores.json'))
rep=open(base+'report/report.md',encoding='utf-8').read().split('\n')
def agrees(printed, value):
    """printed string equals value rounded to its decimals (either half rule)."""
    if printed in ('null','-',''): return value is None
    if value is None: return False
    p=printed.replace(',','').replace('+','')
    dec=len(p.split('.')[1]) if '.' in p else 0
    q=Decimal(1).scaleb(-dec)
    dv=Decimal(repr(float(value)))
    a=dv.quantize(q,rounding=ROUND_HALF_EVEN); b=dv.quantize(q,rounding=ROUND_HALF_UP)
    return Decimal(p)==a or Decimal(p)==b or abs(Decimal(p)-dv)<=q/2
bad=[];n_checked=0
row=None;mode=None;table=None
cur_comp=None
for i,line in enumerate(rep[202:859],203):
    h=re.match(r'\*\*Row (S[0-9xK-]+): the differences from the runs of ([0-9,]+) steps',line)
    if h:
        row=h.group(1); mode='comparisons' if h.group(2)=='4,000' else 'comparisons_at_2000_steps'; continue
    if line.startswith('### Row'): row=None
    if line.startswith('| difference | first | second'): table='d'; continue
    if line.startswith('| difference | row | mean'): table='rows'; continue
    if line.startswith('|---'): continue
    if not line.startswith('|'): 
        if table and line.strip()=='' : pass
        if not line.startswith('|') and line.strip(): table=None
        continue
    cells=[c.strip() for c in line.strip().strip('|').split('|')]
    if table=='d' and row:
        name=cells[0].strip('`'); c=m[row][mode][name]
        exp=[c['first'],c['second'],c['score'],c['n']]+list(c['d'])+[c['mean'],c['sd'],c['margin'],c['bound'],c.get('caught_nine_in_ten')]
        got=cells[1:]
        for j,(g,e) in enumerate(zip(got,exp)):
            n_checked+=1
            g2=g.strip('`')
            if j<3: ok=(g2==e)
            elif j==3: ok=(int(g2)==e)
            else: ok=agrees(g2,e)
            if not ok: bad.append((i,row,mode,name,j,g,e))
        # recompute mean and sd from d
        d=c['d']
        if abs(statistics.mean(d)-c['mean'])>1e-12 or abs(statistics.stdev(d)-c['sd'])>1e-12: bad.append((i,row,mode,name,'mean/sd of making not from d',statistics.mean(d),statistics.stdev(d)))
    elif table=='rows' and row:
        if cells[0]: cur_comp=cells[0].strip('`')
        c=m[row][mode][cur_comp]; r=cells[1]
        rr=c['rows'][r]
        mean=c['mean'] if r=='all' else rr['mean']
        exp=[mean,rr['recall_first'],rr['recall_second']]
        for g,e in zip(cells[2:5],exp):
            n_checked+=1
            if not agrees(g,e): bad.append((i,row,mode,cur_comp,r,g,e))
        if r=='all':
            n_checked+=1
            if cells[5]!=str(c['rows_disagree_in_sign']).lower(): bad.append((i,row,mode,cur_comp,'disagree',cells[5],c['rows_disagree_in_sign']))
print('cells checked against making 1:',n_checked,'bad:',len(bad))
for b in bad: print(b)
# every comparison of the making appears in the report?
for row in m:
    for mode in ('comparisons','comparisons_at_2000_steps'):
        for name in m[row][mode]:
            pass
# recompute d from scores.json
def run(arm,seed,steps): return f"{arm}_s{seed}"+('' if steps==2000 else f'_{steps}')
def val(side,score,seed,steps,row,name):
    if side.startswith('rule') or side.startswith('prior'):
        return s['rules']['main'][side][score]
    if side=='2D-P': return s['runs'][run('2D-P',seed,2000)]['own']['main'][score]
    if side=='2D-P.four_pictures':
        r=s['runs'][run('2D-P',seed,2000)]['own']
        for k in r:
            pass
        return None
    if side=='R.own_family': return s['runs'][run('R',seed,steps)]['own']['own_family'][score]
    tset='eye6006' if (name.endswith('.eye6006') and side=='N') else 'own'
    return s['runs'][run(side,seed,steps)][tset]['main'][score]
nd=0;badd=[];skipped=[]
for row in m:
    for mode,steps in (('comparisons',4000),('comparisons_at_2000_steps',2000)):
        for name,c in m[row][mode].items():
            try:
                d=[val(c['first'],c['score'],i,steps,row,name)-val(c['second'],c['score'],i,steps,row,name) for i in range(3)]
            except Exception as e:
                skipped.append((row,mode,name,repr(e)[:80])); continue
            nd+=1
            if max(abs(a-b) for a,b in zip(d,c['d']))>1e-12: badd.append((row,mode,name,d,c['d']))
print('differences recomputed from scores.json:',nd,'bad:',len(badd),'skipped:',len(skipped))
for b in badd: print(b)
for b in skipped: print(b)
print(list(s['runs']['2D-P_s0']['own'].keys()))
print(list(s['runs']['N_s0'].keys()))
