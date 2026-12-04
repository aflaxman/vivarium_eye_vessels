import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import numpy as np
import floor_experiment as fe
import cont_measures as cm
import pictures as pc
t = time.time()
device = "triton_3mm"
print(fe.targets(device))
linear, white = fe.load_linear(device, "lobules_6001_3")
print({k: (v.shape, float(v.mean())) for k, v in linear.items()}, white)
pics = fe.floored(linear, white, device, {"superficial": (0.14, 4.0, "max"), "deep": (0.14, 4.0, "max")}, 1)
print({k: (v.dtype, v.shape, float(np.asarray(v).mean())) for k, v in pics.items()})
reg = pc.regions(pics["superficial"], fe.rd.UM[device], device)
for slab in ("superficial", "deep"):
    img = pics[slab].astype(float)
    print(slab, cm.floor(img, reg["ring"], cm.white(img), fe.rd.UM[device]))
# the chain's own picture for comparison
orig = fe.rd.read_grey(fe.RENDERS / device / "lobules_6001_3__s1__superficial.png").astype(float)
print("own picture:", cm.floor(orig, reg["ring"], cm.white(orig), fe.rd.UM[device]))
plain = fe.floored(linear, white, device, {"superficial": (0.0, 4.0, "max"), "deep": (0.0, 4.0, "max")}, 1)
print("no floor added: pixels that differ from the chain's own picture:", int((np.asarray(plain["superficial"]).astype(int) != orig.astype(int)).sum()), "of", orig.size)
print(f"{time.time() - t:.1f} s")
