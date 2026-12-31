import json; from base import *
q=json.load(open('r4.json'))
for nm in ('par','cross'):
    print(nm,'distance um: real / made', [(lo*10,round(float(np.mean([v[f'prof_{nm}_{lo}0um'] for x,v in q.items() if x[:4]=='real'])),2),round(float(np.mean([v[f'prof_{nm}_{lo}0um'] for x,v in q.items() if x[:4]=='made'])),2)) for lo in range(1,10)])
