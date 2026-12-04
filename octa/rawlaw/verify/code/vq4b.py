"""Why does my static reading on the outer band of the core keep falling with the signal (0.029 at 28.5 dB) where the
colleague's has a floor (0.044 to 0.050)? Two candidates: (a) the lines lifted by bulk motion, which I left out;
(b) the signal by which the voxels are binned: the voxel's own signal in the other two repeats (mine: in static
tissue that is the same speckle grain) or the mean signal of the neighbourhood (the colleague: neighbouring places,
another speckle). Four-band decorrelation of the pair (0,1), outer band, avascular core and under the bed.
    python -I vq4b.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
lin = lambda code: 10 ** ((code.astype(np.float32) / 4 - 5) / 10)
dec = lambda code: (code.astype(np.float32) / 255) ** 2
S23 = lin(np.load(out + "/S23.npy")); Da = dec(np.load(out + "/D4a.npy"))
sel = np.load(out + "/sel.npz")
NP, NX, NZ = Da.shape
zezm, r_um, footm, cw, lift = sel["zez"].astype(int), sel["r_um"], sel["foot"], sel["col_wide"], sel["lift"]
far = ndi.distance_transform_edt(~(cw | footm), sampling=(v.UM_Y, v.UM_X))
okline = (lift[0] < np.median(lift[0]) + 0.01)[:, None]
zz = np.arange(NZ)[None, None, :]
band = (zz >= zezm[..., None]) & (zz < zezm[..., None] + 22)
own = ndi.uniform_filter(S23, (1, 3, 3), mode="nearest")
nb = S23.copy(); nb[1:-1] = 0.5 * (S23[:-2] + S23[2:])
local = ndi.uniform_filter(nb, (1, 5, 3), mode="nearest")          # the two neighbouring places, 5 A-lines x 3 rows: another speckle
res = {}
for lines_name, lines in (("lifted lines left out", okline), ("all lines", np.ones_like(okline))):
    core = ((r_um <= 150) & ~footm & ~cw & lines)[..., None] & band
    bed = ((far > 40) & (r_um > 320) & lines)[..., None] & band
    for sig_name, sig in (("own signal of the voxel (repeats 2 and 3)", own), ("mean signal of the neighbouring places", local)):
        row = {}
        for lo in (13.5, 16.5, 19.5, 22.5, 25.5, 28.5):
            sb = (sig >= 10 ** ((lo - 1.5) / 10)) & (sig < 10 ** ((lo + 1.5) / 10))
            c_, b_ = Da[core & sb], Da[bed & sb]
            if c_.size >= 300 and b_.size >= 300:
                row[f"{lo}dB"] = [round(float(c_.mean()), 4), round(float(b_.mean()), 4), int(c_.size)]
        res[f"{lines_name}; binned by the {sig_name}"] = row
        print(f"{lines_name}; binned by the {sig_name}: core / under the bed (core voxels)\n   " + "; ".join(f"{k}: {val[0]} / {val[1]} ({val[2]})" for k, val in row.items()))
json.dump(res, open(out_json, "w"), indent=1)
