"""Other local backgrounds for the deep picture alone: python disp_try.py KEPT X.json 'AMOUNT:SIGMA:GAIN' ... ; [out=FOLDER] writes the pictures"""
import sys; sys.path[:0]=["/dev/shm/look2"]
from es import *  # noqa: F401,F403
import dataclasses, oriented_now as O
from PIL import Image
folder,xf=sys.argv[1:3]; x=json.loads(Path(xf).read_text()); [x.setdefault(n,v) for n,v in (("loss_pow",1.0),("grain",0.0),("veil_cv",0.0),("veil_pow",1.0))]; cam=camera_of({**BASE,**places(x)}); K=load(folder,["2001","2005","6001"]); out=next((Path(q[4:]) for q in sys.argv[3:] if q[:4]=="out="),None)
print("".ljust(16)+" ".join(n.rjust(5) for n in ("u10","u20","u30","u40","u60","v10","v20","v30","v40","v50","v60"))+"   mean p60 p80 p90 p97 | black | target u 76 54 38 28 13 v 54 -4 -23 -11 2 6; greys of the prints:", [round(v) for v in np.mean([[get(C+d)[OK].mean(),*[np.percentile(get(C+d)[OK],q) for q in (60,80,90,97)],100*(get(C+d)[OK]<=1).mean()] for n,(u,d) in PAIRS.items() if n!="zheng"],0)])
for i,a in enumerate([q for q in sys.argv[3:] if q[:4]!="out="]):
    am,si,ga=(list(map(float,a.split(":")))+[1.0])[:3]; d=dataclasses.replace(cam.display,local_background=(am,si),white=cam.display.white/ga); c=dataclasses.replace(cam,display=d); R=[]; G=[]
    for e,k in K.items():
        p=deep_picture(k,x,c,k["unit"],k["pitch"]); q=np.asarray(p,float); r=O.row(q); R.append([r[j] for j in (0,1,2,3,4,8,9,10,11,12,13)]); G.append([q[OK].mean(),*[np.percentile(q[OK],z) for z in (60,80,90,97)],100*(q[OK]<=1).mean()])
        if out: out.mkdir(exist_ok=True); Image.fromarray(p).save(out/f"D{i}_{e}_deep.png")
    print(a.ljust(16)+" ".join(f"{100*v:5.0f}" for v in np.mean(R,0))+"   "+" ".join(f"{v:4.0f}" for v in np.mean(G,0)),flush=True)
