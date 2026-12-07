import re, json
base='/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/'
src={'protocol':'protocol/protocol.md','addendum_1':'protocol/addendum_1.md','addendum_2':'protocol/addendum_2.md','FORMAT':'reading/records/FORMAT.md','SILENCES':'reading/SILENCES.md','COORDINATOR':'COORDINATOR.md','DISCLOSURES':'DISCLOSURES.md','gate_report':'gate/report.md'}
def alnum(s): return re.sub(r'[^0-9A-Za-z]+','',s).lower()
texts={k:open(base+v,encoding='utf-8').read() for k,v in src.items()}
# build alnum text with map back to line numbers
maps={}
for k,t in texts.items():
    chars=[];lines=[]
    ln=1
    for ch in t:
        if ch=='\n': ln+=1
        if ch.isalnum() and ch.isascii():
            chars.append(ch.lower()); lines.append(ln)
    maps[k]=(''.join(chars),lines,t.split('\n'))
def heading(k,ln):
    L=maps[k][2]
    hs=[]
    for i in range(ln-1,-1,-1):
        if L[i].startswith('#'):
            hs.append(L[i].strip()[:70]); 
            if L[i].startswith('## ') or L[i].startswith('# '): break
            if len(hs)>=2: break
    return ' << '.join(hs)
out=json.load(open(base+'report/attack_claims/work/quotes_found.json'))
for o in out:
    a=alnum(o['quote'])
    found=[]
    for k,(t,lines,L) in maps.items():
        p=t.find(a)
        if p>=0:
            n=t.count(a)
            found.append((k,lines[p],n,heading(k,lines[p])))
    print(f"R{o['line']:>5} | {o['quote'][:70]!r}")
    print(f"        before: ...{o['before'][-80:]!r}  after: {o['after'][:60]!r}")
    for f in found: print(f"        FOUND {f[0]} line {f[1]} (x{f[2]}) under: {f[3]}")
