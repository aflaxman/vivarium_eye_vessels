import numpy as np
from PIL import Image
g=lambda f: np.asarray(Image.open(f).convert("L"),float)
D="/dev/shm/look2/"
for e in range(177,186):
    a,b,c=g(f"{D}pk4p/pk_{e}_deep.png"),g(f"{D}pk4/pk_{e}_deep.png"),g(f"{D}pk4pn/pk_{e}_deep.png")
    s,t=g(f"{D}pk4p/pk_{e}.png"),g(f"{D}pk4pn/pk_{e}.png"); r=np.abs(s-t).mean(1); rows=np.nonzero(r>1)[0]
    print(e,"same as built:",np.abs(a-b).max(),"| rows changed by events:",len(rows),(rows.min(),rows.max()) if len(rows) else "", "| mean grey deep %.1f superficial %.1f"%(a.mean(),s.mean()))
