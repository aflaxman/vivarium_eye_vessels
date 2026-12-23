"""How the fine strands of a picture bend, and how rough the walls of its wide vessels are.
Strands: ridges of the picture away from wide vessels and the dark centre, between junctions and ends, at least 60 um long:
their turning (degrees over 30 um of course, steps of 10 um of an evened path), the share of them that run nearly straight
(chord over course above 0.97 over 60 um), their length, and the share of all ridge length that lies in strands of 60 um and more.
Walls: of vessels at least 40 um wide the line at half height, and how far it strays from itself evened over 60 um (um, rms).
python curl.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.measure import find_contours
from skimage.morphology import skeletonize
from by_rim import centre
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 3  # pixels of 3.33 um
UM = 10 / Z


def ordered(pix):
    """The pixels of a strand in the order of its course."""
    s = {tuple(v) for v in pix}
    def beside(p):
        return [(p[0] + i, p[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (p[0] + i, p[1] + j) in s]
    ends = [p for p in s if len(beside(p)) <= 1]
    if not ends:
        return None
    out = [ends[0]]; seen = {ends[0]}
    while True:
        go = [q for q in beside(out[-1]) if q not in seen]
        if not go:
            break
        go.sort(key=lambda q: (q[0] - out[-1][0]) ** 2 + (q[1] - out[-1][1]) ** 2)
        out.append(go[0]); seen.add(go[0])
    return np.array(out, float)


def curl(path, low=0.10, least=60.0):
    p = at_the_tissue(grey(path), reference).astype(float)
    m = nd.binary_dilation(centre(p), iterations=2)
    q = nd.zoom(p, Z, order=3)
    s = nd.gaussian_filter(q, 0.7 * Z)
    e = hessian_matrix_eigvals(hessian_matrix(q, sigma=1.0 * Z, order="rc", use_gaussian_derivatives=False))[1]
    ridge = np.maximum(-e, 0) * (1.0 * Z) ** 2
    line = skeletonize(ridge > low * np.percentile(ridge, 95))
    trunk = nd.binary_opening(s > 175, iterations=int(1.15 * Z))
    wide = nd.binary_dilation(trunk, iterations=int(1.2 * Z))
    out = nd.zoom(m.astype(float), Z, order=0) > 0.5
    line &= ~wide & ~out
    n = nd.convolve(line.astype(int), np.ones((3, 3), int), mode="constant") - 1
    joint = line & (n >= 3)
    lab, k = nd.label(line & ~nd.binary_dilation(joint, iterations=1), np.ones((3, 3)))
    turns, straight, lengths, total = [], [], [], 0.0
    for i, box in enumerate(nd.find_objects(lab), 1):
        pix = np.argwhere(lab[box] == i)
        if len(pix) < 4:
            continue
        c = ordered(pix)
        if c is None or len(c) < 4:
            continue
        c = c * UM
        w = np.exp(-0.5 * (np.arange(-6, 7) * UM / 7.0) ** 2); w /= w.sum()
        pad = np.pad(c, ((6, 6), (0, 0)), mode="reflect", reflect_type="odd") if len(c) > 7 else None
        if pad is None:
            total += np.hypot(*np.diff(c, axis=0).T).sum(); continue
        c = np.stack([np.convolve(pad[:, a], w, "valid") for a in (0, 1)], 1)
        step = np.hypot(*np.diff(c, axis=0).T); at = np.r_[0, np.cumsum(step)]
        total += at[-1]
        if at[-1] < least:
            continue
        g = np.arange(0, at[-1], 10.0); f = np.stack([np.interp(g, at, c[:, a]) for a in (0, 1)], 1)
        lengths.append(at[-1])
        d = np.diff(f, axis=0); th = np.unwrap(np.arctan2(d[:, 0], d[:, 1]))
        if len(th) > 3:
            turns.append(np.abs(th[3:] - th[:-3]))
        if len(f) > 6:
            straight.append(np.hypot(*(f[6:] - f[:-6]).T) / 60.0)
    turns = np.degrees(np.concatenate(turns)); straight = np.concatenate(straight)
    # walls
    far = nd.binary_dilation(nd.binary_opening(s > 175, iterations=int(1.7 * Z)), iterations=int(1.0 * Z))
    rough = []
    for c in find_contours(nd.gaussian_filter(q, 0.35 * Z), 150.0):
        if len(c) < 60:
            continue
        ij = np.clip(np.round(c).astype(int), 0, q.shape[0] - 1)
        on = far[ij[:, 0], ij[:, 1]] & ~out[ij[:, 0], ij[:, 1]]
        at = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))] * UM
        g = np.arange(0, at[-1], 3.0); f = np.stack([np.interp(g, at, c[:, a] * UM) for a in (0, 1)], 1); o = np.interp(g, at, on.astype(float)) > 0.99
        r = f - nd.gaussian_filter1d(f, 60 / 2.355 / 3.0, axis=0); r = np.hypot(r[:, 0], r[:, 1])
        o = nd.binary_erosion(o, iterations=8)
        rough.append(r[o])
    rough = np.concatenate(rough) if rough else np.array([np.nan])
    lengths = np.array(lengths)
    return dict(turn=turns.mean(), turn50=np.median(turns), turn90=np.percentile(turns, 90), straight=(straight > 0.97).mean(), bent=(straight < 0.85).mean(),
                length=lengths.mean(), long_share=lengths.sum() / total, rough=np.sqrt(np.mean(rough**2)), wall=len(rough) * 3 / 1000)


if __name__ == "__main__":
    print(f"{'':11s} turn over 30 um: mean  p50  p90 | straight  bent | strand  share in long | wall um rms  (mm of wall)")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); r = curl(path)
        print(f"{n:11s} {r['turn']:21.1f} {r['turn50']:4.1f} {r['turn90']:4.1f} | {r['straight']:8.3f} {r['bent']:5.3f} | {r['length']:6.1f} {r['long_share']:14.3f} | {r['rough']:11.2f}  ({r['wall']:.1f})")
