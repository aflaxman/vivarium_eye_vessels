"""How threads meet: at every place where three ridges join, the smallest and the largest angle between the arms (each arm 45 um long), for ridges
above a low and a high level; share of joints with a smallest angle below 50 degrees (a merging at a slant), of joints like a T (the largest above 155
and the others between 70 and 110), joints per mm2; and how the brightness of the three arms differs (faintest over brightest).
python joints.py NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from scipy import ndimage as nd
from skimage.feature import hessian_matrix, hessian_matrix_eigvals
from skimage.morphology import skeletonize
from by_rim import centre
from uneven import at_the_tissue, grey, reference
Z = 3
ARM = int(45 / 10 * Z / 1.1)


def arms(line, at):
    """Follow each branch that leaves a joint for ARM pixels; the end places."""
    out = []
    y0, x0 = at
    near = [(y0 + i, x0 + j) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) if max(abs(i), abs(j)) == 2 and line[y0 + i, x0 + j]]
    used = {(y0 + i, x0 + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    groups = []
    for p in near:
        for g in groups:
            if any(max(abs(p[0] - q[0]), abs(p[1] - q[1])) <= 1 for q in g):
                g.append(p); break
        else:
            groups.append([p])
    for g in groups:
        path = [g[0]]; seen = used | set(g)
        for _ in range(ARM):
            y, x = path[-1]
            nxt = [(y + i, x + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and line[y + i, x + j] and (y + i, x + j) not in seen]
            if not nxt:
                break
            nxt.sort(key=lambda q: abs(q[0] - y) + abs(q[1] - x)); path.append(nxt[0]); seen.update(nxt)
        if len(path) >= 0.7 * ARM:
            out.append(path)
    return out


def joints(path, level):
    p = at_the_tissue(grey(path), reference).astype(float)
    m = nd.binary_dilation(centre(p), iterations=2)
    q = nd.zoom(p, Z, order=3); s = nd.gaussian_filter(q, 0.7 * Z)
    e = hessian_matrix_eigvals(hessian_matrix(q, sigma=1.1 * Z, order="rc", use_gaussian_derivatives=False))[1]
    r = np.maximum(-e, 0); line = skeletonize(r > level * np.percentile(r, 97))
    out = nd.zoom(m.astype(float), Z, order=0) > 0.5; line &= ~out
    line[:ARM + 3] = line[-ARM - 3:] = False; line[:, :ARM + 3] = line[:, -ARM - 3:] = False
    n = nd.convolve(line.astype(int), np.ones((3, 3), int)) - 1
    lab, k = nd.label(line & (n >= 3), np.ones((3, 3)))
    rows = []
    for y, x in nd.center_of_mass(lab > 0, lab, np.arange(1, k + 1)):
        y, x = int(round(y)), int(round(x))
        a = arms(line, (y, x))
        if len(a) != 3:
            continue
        v = np.array([np.mean(b[len(b) // 2 :], axis=0) - (y, x) for b in a]); t = np.sort(np.degrees(np.arctan2(v[:, 0], v[:, 1])) % 360)
        gaps = np.sort([t[1] - t[0], t[2] - t[1], 360 - t[2] + t[0]])
        g = np.array([np.mean([s[c] for c in b[3:]]) for b in a])
        rows.append((*gaps, g.min() / g.max(), g.max()))
    return np.array(rows), (~out).sum() * (0.01 / Z) ** 2


if __name__ == "__main__":
    for level in (0.25, 0.45, 0.65):
        print(f"ridges above {level}:   joints/mm2   smallest angle p10 p25 p50  | <50 deg   T-like | faint/bright p25 p50")
        for g in sys.argv[1:]:
            n, path = g.split("=", 1); a, area = joints(path, level)
            t = (a[:, 2] > 155) & (a[:, 0] > 70)
            print(f"  {n:12s} {len(a) / area:14.1f}   {np.percentile(a[:, 0], 10):12.0f} {np.percentile(a[:, 0], 25):4.0f} {np.median(a[:, 0]):4.0f} | {(a[:, 0] < 50).mean():7.3f} {t.mean():7.3f} | {np.percentile(a[:, 3], 25):8.2f} {np.median(a[:, 3]):5.2f}")
