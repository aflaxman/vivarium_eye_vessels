"""net_stir.py IN_PATTERN OUT EYES AMP_UM WAVE_LO WAVE_HI [BEDS=2,3 [REGION=0 [STEPS=12]]] : the finished beds of a network stirred like a fluid: every node of the beds goes along a smooth plane flow without sources (the curl of a noise whose wavelengths lie between WAVE_LO and WAVE_HI um) until it has moved AMP_UM on average (root mean square of the way at even speed), so that
neighbouring lines bend together, no line crosses another and none is cut. REGION > 0: the speed changes from place to place over so many um between .3 and 1.7 of its mean. What ties the beds to the layers above keeps its upper end. A trial: noise by a generator, one flow an eye."""
import os, pickle, sys
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as nd
from scipy.special import ndtr
pattern, out, eyes = sys.argv[1], sys.argv[2], list(map(int, sys.argv[3].split(","))); AMP, LO, HI = map(float, sys.argv[4:7]); BEDS = list(map(int, (sys.argv[7] if len(sys.argv) > 7 else "2,3").split(","))); REGION = float(sys.argv[8]) if len(sys.argv) > 8 else 0.0; STEPS = int(sys.argv[9]) if len(sys.argv) > 9 else 12
H = 0.01  # mm


def band(rng, n, lo, hi):
    f = np.fft.rfftn(rng.standard_normal((n, n))); fx, fy = np.meshgrid(np.fft.fftfreq(n, H * 1000), np.fft.rfftfreq(n, H * 1000), indexing="ij"); k = np.hypot(fx, fy); m = (k > 1 / hi) & (k < 1 / lo); w = np.where(m, 1.0 / np.maximum(k, 1e-9), 0.0); z = np.fft.irfftn(f * w, (n, n), axes=(0, 1)); return z / z.std()
def one(e):
    with np.errstate(all="ignore"):
        nd_, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); nd_ = nd_.copy(); x, y = nd_["x"].to_numpy(float).copy(), nd_["y"].to_numpy(float).copy(); a, b, bed = (sg[k].to_numpy() for k in ("a", "b", "bed")); mine = np.zeros(len(x), bool); m = np.isin(bed, BEDS); mine[a[m]] = mine[b[m]] = True
        held = np.zeros(len(x), bool); u = np.isin(bed, [q for q in (0, 1) if q not in BEDS]) | np.isin(sg["role"].to_numpy(), (0,)); held[a[u]] = held[b[u]] = True; mine &= ~held
        x0, y0 = x.min() - 0.3, y.min() - 0.3; n = int(np.ceil(max(x.max() - x0, y.max() - y0) / H)) + 30; rng = np.random.default_rng([e, 9091]); psi = band(rng, n, LO, HI); vy, vx = np.gradient(psi); vx, vy = vx, -vy  # psi[i, j]: i along x, j along y
        dx, dy = np.gradient(psi); vx, vy = dy, -dx; s = np.sqrt((vx**2 + vy**2).mean()); vx, vy = vx / s, vy / s
        if REGION > 0: z = nd.gaussian_filter(rng.standard_normal((n, n)), REGION / 2.355 / 1000 / H, mode="wrap"); g = 0.3 + 1.4 * ndtr(z / z.std()); vx, vy = vx * g, vy * g
        px, py = x[mine], y[mine]; step = AMP / 1000 / STEPS
        def at(px, py): c = [(px - x0) / H, (py - y0) / H]; return nd.map_coordinates(vx, c, order=1, mode="nearest"), nd.map_coordinates(vy, c, order=1, mode="nearest")
        for _ in range(STEPS): ax, ay = at(px, py); bx, by = at(px + step * ax / 2, py + step * ay / 2); px, py = px + step * bx, py + step * by
        moved = np.hypot(px - x[mine], py - y[mine]) * 1000; l0 = np.hypot(x[a] - x[b], y[a] - y[b])[m].sum(); x[mine], y[mine] = px, py; l1 = np.hypot(x[a] - x[b], y[a] - y[b])[m].sum(); nd_["x"], nd_["y"] = x.astype(nd_["x"].dtype), y.astype(nd_["y"].dtype); pickle.dump((nd_, sg, meta, grid), open(f"{out}/pk_{e}.pkl", "wb"))
    return f"{e}: moved {np.sqrt((moved**2).mean()):.1f} um (most {moved.max():.0f}), length x {l1 / l0:.3f}"
if __name__ == "__main__":
    os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for t in pool.imap(one, eyes): print(t, flush=True)
