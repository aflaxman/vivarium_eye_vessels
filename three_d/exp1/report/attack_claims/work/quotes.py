import re, json, sys
base='/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/'
src={'protocol':'protocol/protocol.md','addendum_1':'protocol/addendum_1.md','addendum_2':'protocol/addendum_2.md','FORMAT':'reading/records/FORMAT.md','SILENCES':'reading/SILENCES.md','COORDINATOR':'COORDINATOR.md','DISCLOSURES':'DISCLOSURES.md','gate_report':'gate/report.md'}
def norm(s, strict=False):
    s=s.replace('“','"').replace('”','"').replace('‘',"'").replace('’',"'")
    if not strict:
        s=s.replace('**','').replace('"','').replace("'",'').replace('`','')
    s=re.sub(r'\s+',' ',s)
    return s.strip()
texts={k:open(base+v,encoding='utf-8').read() for k,v in src.items()}
ntexts={k:norm(v) for k,v in texts.items()}
stexts={k:norm(v,True) for k,v in texts.items()}
rep=open(base+'report/report.md',encoding='utf-8').read().split('\n')
out=[]
for i,line in enumerate(rep,1):
    for mm in re.finditer('“(.*?)”',line):
        q=mm.group(1)
        nq=norm(q); sq=norm(q,True)
        where=[k for k,t in ntexts.items() if nq in t]
        strict=[k for k,t in stexts.items() if sq in t]
        ctx=line[max(0,mm.start()-110):mm.start()]
        after=line[mm.end():mm.end()+70]
        out.append(dict(line=i,quote=q,where=where,strict=strict,before=ctx,after=after))
json.dump(out,open(base+'report/attack_claims/work/quotes_found.json','w'),indent=1,ensure_ascii=False)
print(len(out),'quotes')
print('not found anywhere:',sum(1 for o in out if not o['where']))
for o in out:
    if not o['where']:
        print(o['line'],repr(o['quote'][:200]))
print('found loose but not strict:',sum(1 for o in out if o['where'] and not o['strict']))
for o in out:
    if o['where'] and not o['strict']:
        print(o['line'],o['where'],repr(o['quote'][:160]))
