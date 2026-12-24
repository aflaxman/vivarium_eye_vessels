"""The grey inside the widest vessels: for the axis of vessels 26-36 um and above 36 um wide in the picture: mean grey of the axis (of 255), share of the axis at 250 and more,
and the grey half way to the wall less that of the axis.   python core.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
T = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"
sys.path[:0] = [T + "/port", T, "/dev/shm/look2"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
Z = 4; UM = 10 / Z


def core(raw):
    """raw: the picture as grey numbers of 300 px over 3 mm (0 to 255)."""
    p = np.asarray(raw, float); p = p * (255.0 / max(p.max(), 1.0)) if p.max() < 200 else p
    q = nd.zoom(p, Z, order=1); soft = nd.gaussian_filter(q, 1.0 * Z); body = soft > 0.55 * 255; body = nd.binary_fill_holes(nd.binary_closing(body, iterations=Z)) if False else nd.binary_closing(body, iterations=Z); half = nd.distance_transform_edt(body) * UM; line = skeletonize(body); n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1; line &= ~nd.binary_dilation(line & (n >= 3), iterations=2 * Z)
    lab, k = nd.label(line, np.ones((3, 3))); size = np.bincount(lab.ravel()); line &= size[lab] * UM > 80; w = 2 * nd.gaussian_filter1d(half, 1.0, axis=0); ys, xs = np.nonzero(line); wide = 2 * half[ys, xs]; g = q[ys, xs]; far, idx = nd.distance_transform_edt(~line, return_indices=True); out = []
    for lo, hi in ((26, 36), (36, 200)):
        s = (wide >= lo) & (wide < hi)
        if s.sum() * UM < 300: out += [np.nan] * 3; continue
        own = np.zeros(line.shape, bool); own[ys[s], xs[s]] = True; near = own[idx[0], idx[1]]; hw = half[idx[0], idx[1]]; mid = near & (far * UM > 0.4 * hw) & (far * UM < 0.65 * hw); out += [float(g[s].mean()), float((g[s] >= 250).mean()), float(q[mid].mean() - g[s].mean())]
    return out


if __name__ == "__main__":
    from uneven import grey
    print(f"{'':16s}   26-36 um: axis  white  side-axis |  >36 um: axis  white  side-axis")
    for a in sys.argv[1:]:
        n, path = a.split("=", 1); v = core(grey(path)); print(f"{n:16s}" + f"{v[0]:16.1f}{v[1]:7.2f}{v[2]:9.1f}   |{v[3]:14.1f}{v[4]:7.2f}{v[5]:9.1f}")
