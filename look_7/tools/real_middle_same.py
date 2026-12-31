"""real_middle_same.py FOLDER OUT [BELT=90] : a control. Pictures made of the real vessels of the five pairs (inject_lines.py, eyes 900-904 = PAIRS) in which the dark middle and a belt of BELT um about it are those of the real scan of the SAME eye, place for place; blend over 40 um. Stays on the machine."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from PIL import Image
from scipy import ndimage as nd
PAIRS = ["good053", "good062", "good068", "good074", "good077"]
if __name__ == "__main__":
    folder, out = sys.argv[1:3]; belt = float(sys.argv[3]) if len(sys.argv) > 3 else 90.0; os.makedirs(out, exist_ok=True); L = lambda f: np.asarray(Image.open(f).convert("L"), float)
    for f in sorted(glob.glob(folder + "/pk_9*_deep.png")):
        e = int(os.path.basename(f).split("_")[1]); k = PAIRS[e - 900]; dark = np.load(f"/dev/shm/d/real_means/lines/{k}_middle.npy"); a, r = L(f), L(f"{S}/real/aroma_open/{k}_deep.png"); q = (nd.distance_transform_edt(dark) - nd.distance_transform_edt(~dark)) * 10; w = np.clip((q + belt + 20) / 40, 0, 1)
        far = (q < -belt) & (q > -400); gain = 1.0; Image.fromarray(np.clip(np.rint(a * gain * (1 - w) + r * w), 0, 255).astype(np.uint8)).save(f"{out}/{os.path.basename(f)}"); print(os.path.basename(f), k[-3:], "grey mine", round(a[far].mean(), 1), "real", round(r[far].mean(), 1), "share real", round(w.mean(), 3))
