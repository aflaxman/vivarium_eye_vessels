"""Pictures of a kind of haze: python haze_pics.py CANDIDATES.json NAME OUT EYES"""
import sys, json, pickle; sys.path[:0]=["/dev/shm/look2"]
from pathlib import Path
from PIL import Image
import haze_lab
c=json.load(open(sys.argv[1]))[sys.argv[2]]; c=c.get("c",c); out=Path(sys.argv[3]); out.mkdir(exist_ok=True)
for e in sys.argv[4].split(","):
    k=pickle.load(open(f"/dev/shm/look2/lab/lab_{e}.pkl","rb")); q=dict(c); g=q.pop("grey",None); mo,ow,lo=q.pop("most",None),q.pop("own",None),q.pop("loss",None); a,b=haze_lab.shown(k,haze_lab.haze(k,int(e),**q),g,mo,ow,lo); Image.fromarray(a).save(out/f"pk_{e}_deep.export.png"); Image.fromarray(b).save(out/f"pk_{e}_deep.png")
print("ok",c)
