from base import *
ims, labs = [], []
for kind, i in (('real', 5), ('real', 8), ('real', 22), ('real', 14), ('made', 2), ('made', 13), ('made', 16), ('made', 23)):
    d = load(f'{ROOT}/{kind}/{i:02d}_deep.png'); u = load(f'{ROOT}/{kind}/{i:02d}_upper.png')
    ims.append(d[:85] * 1.5); labs.append(f'{kind} {i} deep, top 0.85 mm'); ims.append(u[:85] * 1.0); labs.append(f'{kind} {i} upper')
print(sheet(ims, labs, 2, 3.0, 'top.png'))
