"""ring_net.py FOLDER EYES : of the network itself, by distance from the rim that its deep picture shows: mm of vessel in a mm^2 of the deep bed (bed 3), of the crowns (bed 4, role 11), and of the intermediate bed; the share of the deep bed's length in lumens under 0.6 and above 1.3 of its median; junctions of the deep bed in a mm^2."""
import pickle, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from shape import zone
RINGS = ((-0.2, 0.0), (0.0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.45), (0.45, 0.6), (0.6, 0.8), (0.8, 1.1))
f, eyes = sys.argv[1], sys.argv[2].split(","); rows = []
for e in eyes:
    im = np.asarray(Image.open(f"{f}/pk_{e}_deep.png").convert("L")).astype(float); z = zone(im)
    d = (nd.distance_transform_edt(~z) - nd.distance_transform_edt(z)) * 0.01
    nds, sg, meta, grid = pickle.load(open(f"{f}/pk_{e}.pkl", "rb")); cx, cy = meta["field"]["centre"]
    x, y = nds.x.to_numpy(), nds.y.to_numpy(); a, b = sg.a.to_numpy(), sg.b.to_numpy()
    mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; long = np.hypot(x[a] - x[b], y[a] - y[b])
    col, row = np.floor((mx - (cx - 1.5)) / 0.01).astype(int), np.floor(((cy + 1.5) - my) / 0.01).astype(int)
    ins = (col >= 0) & (col < 300) & (row >= 0) & (row < 300); at = np.full(len(mx), np.nan); at[ins] = d[row[ins], col[ins]]
    bed, r = sg.bed.to_numpy(), sg.radius.to_numpy(); med = np.median(r[(bed == 3) & ins])
    dg = np.bincount(np.r_[a[bed >= 3], b[bed >= 3]], minlength=len(x)); jn = np.flatnonzero(dg >= 3)
    jc, jr = np.floor((x[jn] - (cx - 1.5)) / 0.01).astype(int), np.floor(((cy + 1.5) - y[jn]) / 0.01).astype(int); ji = (jc >= 0) & (jc < 300) & (jr >= 0) & (jr < 300); jd = d[jr[ji], jc[ji]]
    out = []
    for lo, hi in RINGS:
        area = ((d > lo) & (d <= hi)).sum() * 1e-4; q = (at > lo) & (at <= hi); s = lambda m: long[q & m].sum() / area
        deep = s(bed == 3); out.append((deep, s(bed == 4), s(bed == 2), s((bed == 3) & (r < 0.6 * med)) / max(deep, 1e-9), s((bed == 3) & (r > 1.3 * med)) / max(deep, 1e-9), ((jd > lo) & (jd <= hi)).sum() / area))
    rows.append(out)
m = np.mean(rows, axis=0); print(f, "median lumen", round(2000 * med, 2), "um")
print("ring mm        " + "".join(f"{lo:>8.2f}" for lo, _ in RINGS))
for k, n in enumerate(("deep mm/mm2", "crowns", "intermediate", "thin share", "wide share", "junctions/mm2")): print(f"{n:15s}" + "".join(f"{v:8.2f}" for v in m[:, k]))
