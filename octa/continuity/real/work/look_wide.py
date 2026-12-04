import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))
import pictures as pc
import sheets as sh
rd = pc.rd
out = []
for device, scan in (("triton_3mm", sh.real_example("triton_3mm", 6)), ("triton_3mm", sh.rendered_example("triton_3mm", "lobules_6001_3"))):
    um = rd.UM[device]
    reg = pc.regions(scan["superficial"], um, device)
    g = sh.grey_rgb(scan["superficial"]).copy()
    edge = reg["wide_mask"] & ~__import__("scipy.ndimage", fromlist=["x"]).binary_erosion(reg["wide_mask"])
    g[edge] = (244, 114, 48)
    ring_edge = reg["ring"] ^ __import__("scipy.ndimage", fromlist=["x"]).binary_erosion(reg["ring"])
    g[ring_edge & ~edge] = (37, 125, 224)
    print(device, "wide share", reg["wide_mask"].mean(), "V", reg["V"], "ring mm2", reg["ring"].sum() * um * um * 1e-6, "bed share", reg["bed"].mean())
    out.append(np.asarray(Image.fromarray(g).resize((g.shape[1] * 3, g.shape[0] * 3), Image.NEAREST)))
Image.fromarray(np.concatenate(out, axis=1)).save(Path(__file__).resolve().parent / "look_wide.png")
