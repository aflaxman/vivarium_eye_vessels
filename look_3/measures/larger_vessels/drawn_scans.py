"""Scans as the randomiser draws them, on saved fields: python drawn_scans.py NETS PREFIX EYE,EYE OUT SEEDS  [AMOUNT]"""
import json, os, sys, pickle
os.environ.setdefault("LOOK2_SRC","/dev/shm/look2/src_v"); sys.path[:0]=["/dev/shm/look2","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from pathlib import Path
from PIL import Image
from whole_camera import camera_of, scene_of
from numbers14 import as_print
from vivarium_eye_vessels.octa import acquire
from vivarium_eye_vessels.octa.randomise import draw
from cs_runs import base_camera
cam=camera_of(base_camera()); nets,prefix,eyes,out,seeds=Path(sys.argv[1]),sys.argv[2],sys.argv[3].split(","),Path(sys.argv[4]),[int(s) for s in sys.argv[5].split(",")]; amount=float(sys.argv[6]) if len(sys.argv)>6 else 1.0; out.mkdir(exist_ok=True)
for e in eyes:
    sc=scene_of(pickle.load(open(nets/f"{prefix}_{e}.pkl","rb")),cam)
    for s in seeds:
        a=draw(cam,1000*int(e)+s,amount=amount); im=acquire.acquire(sc,1000*int(e)+s,a,slabs=("superficial","deep")).images
        for slab,t in (("superficial",""),("deep","_deep")): Image.fromarray(as_print(im[slab])).save(out/f"d{s}_{e}{t}.png")
        print(e,s,"signal %.2f gain %.2f black %.3f speckle %.2f background %.2f defocus %.1f tilt %.2f vignette %.2f floaters %d blinks %d motion %.2f tails %.2f processing %.2f"%(a.signal,a.display_gain,a.black_shift,a.speckle,a.background,a.defocus_um,a.tilt,a.vignette,a.floaters,a.blinks,a.motion,a.tails,a.processing),flush=True)
