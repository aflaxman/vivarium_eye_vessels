import re, json
base='/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/'
src={'protocol':'protocol/protocol.md','addendum_1':'protocol/addendum_1.md','addendum_2':'protocol/addendum_2.md','FORMAT':'reading/records/FORMAT.md','SILENCES':'reading/SILENCES.md','COORDINATOR':'COORDINATOR.md','DISCLOSURES':'DISCLOSURES.md','gate_report':'gate/report.md'}
def alnum(s): return re.sub(r'[^0-9A-Za-z]+','',s).lower()
texts={k:open(base+v,encoding='utf-8').read() for k,v in src.items()}
maps={}
for k,t in texts.items():
    chars=[];lines=[];ln=1
    for ch in t:
        if ch=='\n': ln+=1
        if ch.isalnum() and ch.isascii(): chars.append(ch.lower()); lines.append(ln)
    maps[k]=(''.join(chars),lines,t.split('\n'))
def heading(k,ln):
    L=maps[k][2]
    for i in range(min(ln-1,len(L)-1),-1,-1):
        if re.match(r'#+ ',L[i]): return L[i].strip()[:48]
        if k=='COORDINATOR' and re.match(r'\*\*A\d+',L[i]): return L[i][:48]
        if k=='DISCLOSURES' and re.match(r'\d+\. ',L[i]): return L[i][:30]
    return '(head)'
out=json.load(open(base+'report/attack_claims/work/quotes_found.json'))
for o in out:
    a=alnum(o['quote'])
    found=[]
    for k,(t,lines,L) in maps.items():
        p=t.find(a)
        if p>=0: found.append(f"{k}:{lines[p]}[{heading(k,lines[p])}]")
    print(f"R{o['line']} «{o['quote'][:38]}» <{o['before'][-45:].strip()}> >{o['after'][:42].strip()}< => {' ; '.join(found)}")
