"""lost_four_now.py FOLDER EYES : the rows 7, 8, 9 and 13 of the superficial table of 7.9 by the one reading that gives all eight published ends (softening 1.8 px, mean of the field from 450 um on, square left out, every piece; the lean from the bank 135-270 in the band 1.0)"""
import sys
REL = "SCRATCH/agents/up_rows_check/rel"; sys.path.insert(0, REL)
folder, eyes = sys.argv[1], sys.argv[2].split(","); sys.argv = ["x"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import thin
from scatter_up import g as load
from scatter import middle, E, bank, B1, CORNER, yy, xx
from branches_zed_lib import zed
K = np.ones((3, 3)); BB = bank([9.5, 13.5, 19.0, 27.0]); s, inner, least = 1.8, 450, 1; out = []
for n in eyes:
    raw = load(f"{folder}/pk_{n}.png" if n.isdigit() else n); d = raw.astype(float); m, um = middle(raw / 255.0); m = np.asarray(m); r = np.where(m, -nd.distance_transform_edt(m), nd.distance_transform_edt(~m)) * um; y0, x0 = nd.center_of_mass(m); rho = np.arctan2(yy - y0, xx - x0)
    z = zed(d, (4.8, 6.7), B1)[0]; z9 = (z * np.exp(-2j * rho)).real; zone = (r >= 500) & (E >= 6) & ~CORNER
    q = zed(d, (13.5, 19.0, 27.0), BB)[0]; q = q / np.maximum(np.abs(q), 1e-9); up, side = y0 - yy, xx - x0; h = np.abs(up); p = (h >= 50) & (h < 145) & (np.abs(side) < 100) & (E >= 5) & ~CORNER
    soft = nd.gaussian_filter(d, s); w = (r > inner) & (E >= 0) & ~CORNER; lab, c = nd.label(thin(soft > 1.75 * d[w].mean()), K); size = np.bincount(lab.ravel()); size[0] = 0; b = size[lab] >= least
    D, idx = nd.distance_transform_edt(~b, return_indices=True); D = D * um; k = (D >= 70) & (D < 260) & zone; phi = np.arctan2(idx[0] - yy, idx[1] - xx); o = b & p
    hv = [0.5 * np.degrees(np.angle(x)) if abs(x) > 0 else np.nan for x in (q[o & (up > 0)].sum(), np.conj(q[o & (up < 0)].sum()))]
    out.append([float(D[w].mean()), float(-(z * np.exp(-2j * phi)).real[k].mean()), float(z9[k].mean()), float(np.mean(hv))]); print(n.split("/")[-1], [round(v, 3) for v in out[-1]], flush=True)
a = np.array(out); print("lowest", a.min(0).round(3), "highest", a.max(0).round(3), "mean", a.mean(0).round(4))
