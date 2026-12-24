"""The deep picture of kept networks with the present deep camera: python deep_shot.py OUT.png NET.pkl [SEED]; prints its numbers beside the prints"""
import json, pickle, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import *
from deep_fit import rms, targets
from deep_ring import ring
CAM = {**CAMERA, "offset": 0.018}
if __name__ == "__main__":
    m, sd, groups = targets(); net = pickle.load(open(sys.argv[2], "rb")); d.nets[0] = net; pic = d.picture(0, CAM, int(sys.argv[3]) if len(sys.argv) > 3 else 3); Image.fromarray(pic).save(sys.argv[1]); v = numbers(pic, sys.argv[1]); v["ring"] = ring(pic)
    print("mean", round(float(np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups])), 2), {g: round(rms((np.array(v[g]) - m[g]) / sd[g]), 2) for g in groups})
