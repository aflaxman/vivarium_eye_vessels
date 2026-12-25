"""scatter.py for the upper layer: python scatter_up.py OUT.json NAME=PATTERN ..."""
import sys, json, glob
from scatter import *
S=C+"/controls_19/"; Q=C+"/look10_reader_kit/real/"
UP={"sacconi":Q+"real_1.png","singer":Q+"real_2.png","terheyden":S+"terheyden.png","zheng":S+"zheng.png","kawai":S+"kawai_panel_a.png"}
import scatter
from PIL import Image
def g(p):
    a=np.asarray(Image.open(p).convert("L")); return a if a.shape==(300,300) else np.asarray(Image.open(p).convert("L").resize((300,300),Image.BICUBIC))
scatter.REF=g(UP["sacconi"])
if __name__=="__main__":
    sets={"published":{a:scatter.stats(g(b)) for a,b in UP.items()}}
    for a in sys.argv[2:]:
        name,pat=a.split("="); sets[name]={f:scatter.stats(g(f)) for f in sorted(glob.glob(pat)) if "export" not in f and "deep" not in f}; print(name,len(sets[name]),flush=True)
    json.dump(sets,open(sys.argv[1],"w"))
