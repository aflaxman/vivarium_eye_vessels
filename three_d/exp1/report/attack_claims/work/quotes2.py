import re, json
base='/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/'
src={'protocol':'protocol/protocol.md','addendum_1':'protocol/addendum_1.md','addendum_2':'protocol/addendum_2.md','FORMAT':'reading/records/FORMAT.md','SILENCES':'reading/SILENCES.md','COORDINATOR':'COORDINATOR.md','DISCLOSURES':'DISCLOSURES.md','gate_report':'gate/report.md'}
def alnum(s): return re.sub(r'[^0-9A-Za-z]+','',s).lower()
texts={k:open(base+v,encoding='utf-8').read() for k,v in src.items()}
at={k:alnum(v) for k,v in texts.items()}
out=json.load(open(base+'report/attack_claims/work/quotes_found.json'))
for o in out:
    if not o['where']:
        a=alnum(o['quote'])
        w=[k for k,t in at.items() if a in t]
        print(o['line'], w, repr(o['quote'][:90]))
        if not w:
            # find longest prefix found
            for k,t in at.items():
                lo,hi=0,len(a)
                while lo<hi:
                    mid=(lo+hi+1)//2
                    if a[:mid] in t: lo=mid
                    else: hi=mid-1
                print('    ',k,'prefix len',lo,'of',len(a), '...', a[max(0,lo-30):lo+30])
