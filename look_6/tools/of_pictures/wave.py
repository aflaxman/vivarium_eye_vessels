"""wave.py ZONE NAME=PICTURE[,PICTURE] ... : how the lines of a zone (outer, ring) run and how they lie beside each other.
From every crest of the picture (smoothed with 8 um) the crest is followed for 200 um on either side.
  turn s    : root mean square of the angle (degrees) by which a crest has turned after s um
  straight s: the end-to-end distance after s um of the way, over s
  keeps s   : share of the ways that have stayed above the cut (the zone's median crest) all along s um, of those that start above it
  wave s    : root mean square of the angle between two neighbouring halves of a way of s um
  across t  : the mean brightness t um beside a crest above the cut, over that of the crest
  beside t  : how much the directions agree, t um beside it (mean of cos 2 angle weighted by the strength of the line there)
"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)
UP = 3; PX = 10.0 / UP; H = 4.0


def one(p, zone):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]
    if n != 300: im = np.asarray(Image.fromarray(im.astype(np.float32)).resize((300, 300), Image.LANCZOS)); n = 300
    m = middle(im); d = nd.distance_transform_edt(~m) * 3 / n; edge = np.zeros_like(m); edge[4:-4, 4:-4] = True
    if "singer" in p: edge[:60, :60] = False
    q = {"ring": (d > .05) & (d <= .45), "outer": d > .45}[zone] & edge
    big = nd.zoom(im, UP, order=3, mode="nearest", grid_mode=True); big = nd.gaussian_filter(big, 8.0 / PX); s = 10.0 / PX
    xx = nd.gaussian_filter(big, s, order=(0, 2)); yy = nd.gaussian_filter(big, s, order=(2, 0)); xy = nd.gaussian_filter(big, s, order=(1, 1)); gx = nd.gaussian_filter(big, s, order=(0, 1)); gy = nd.gaussian_filter(big, s, order=(1, 0))
    root = np.sqrt((0.5 * (xx - yy)) ** 2 + xy ** 2); low = 0.5 * (xx + yy) - root; R = np.maximum(-low, 0.0)
    # the direction across a crest is that of the most negative curvature: double angle of the eigenvector of `low`
    c2, s2 = -(0.5 * (xx - yy)) / np.maximum(root, 1e-9), -xy / np.maximum(root, 1e-9)  # across
    ax, ay = np.sqrt(np.maximum(0.5 * (1 + c2), 0)), np.sign(s2) * np.sqrt(np.maximum(0.5 * (1 - c2), 0))
    off = -(gx * ax + gy * ay) / np.where(low < 0, low, -1e9)  # how far across lies the top (px)
    crest = (R > 0) & (np.abs(off) < 0.5) & nd.zoom(q, UP, order=0, grid_mode=True, mode="nearest"); y, x = np.nonzero(crest)
    B = big[y, x]; strong = R[y, x]; keep = strong > np.quantile(strong, 0.3); y, x, B = y[keep].astype(float), x[keep].astype(float), B[keep]; cut = np.median(B)
    rng = np.random.default_rng(5); pick = rng.permutation(len(x))[:12000]; y, x, B = y[pick], x[pick], B[pick]
    read = lambda F, yy_, xx_: nd.map_coordinates(F, [yy_, xx_], order=1, mode="nearest")
    ca, sa = -c2 * R, -s2 * R  # along, double angle, weighted
    steps = int(round(200 / H)); ways = []
    for sign in (1, -1):
        px, py = x.copy(), y.copy(); t = 0.5 * np.arctan2(read(sa, py, px), read(ca, py, px)); ux, uy = sign * np.cos(t), sign * np.sin(t); X, Y, T, V = [px], [py], [np.arctan2(uy, ux)], [read(big, py, px)]
        for k in range(steps):
            px, py = px + ux * H / PX, py + uy * H / PX; o = np.clip(read(off, py, px), -0.35, 0.35); px, py = px + o * read(ax, py, px) * 0.5, py + o * read(ay, py, px) * 0.5
            t = 0.5 * np.arctan2(read(sa, py, px), read(ca, py, px)); vx, vy = np.cos(t), np.sin(t); turn = np.where(vx * ux + vy * uy < 0, -1.0, 1.0); vx, vy = vx * turn, vy * turn; mx, my = 0.5 * ux + 0.5 * vx, 0.5 * uy + 0.5 * vy; l = np.maximum(np.hypot(mx, my), 1e-9); ux, uy = mx / l, my / l
            X.append(px); Y.append(py); T.append(np.arctan2(uy, ux)); V.append(read(big, py, px))
        ways.append((np.array(X), np.array(Y), np.array(T), np.array(V)))
    out = {}
    inside = nd.zoom(q, UP, order=0, grid_mode=True, mode="nearest").astype(float)
    for s_ in (40, 80, 120, 200):
        k = int(round(s_ / H)); a = []; e = []; w = []; g = []
        for X, Y, T, V in ways:
            ok = (B > cut) & (read(inside, Y[k], X[k]) > 0.5); held = V[: k + 1].min(0) > cut * 0.8
            dt = np.angle(np.exp(1j * (T[k] - T[0]))); a.append(dt[ok & held]); path = np.hypot(np.diff(X[: k + 1], axis=0), np.diff(Y[: k + 1], axis=0)).sum(0); e.append((np.hypot(X[k] - X[0], Y[k] - Y[0]) / path)[ok & held]); w.append(held[ok])
            h = k // 2; one_, two = np.arctan2(Y[h] - Y[0], X[h] - X[0]), np.arctan2(Y[k] - Y[h], X[k] - X[h]); g.append(np.angle(np.exp(1j * (two - one_)))[ok & held])
        out[f"turn{s_}"] = np.degrees(np.sqrt((np.concatenate(a) ** 2).mean())); out[f"str{s_}"] = np.concatenate(e).mean(); out[f"keeps{s_}"] = np.concatenate(w).mean(); out[f"wave{s_}"] = np.degrees(np.sqrt((np.concatenate(g) ** 2).mean()))
    ok = B > cut; X0, Y0 = x[ok], y[ok]; nx, ny = read(ax, Y0, X0), read(ay, Y0, X0); l = np.hypot(nx, ny); nx, ny = nx / l, ny / l; zero = B[ok].mean()
    for t in (15, 20, 25, 30, 40, 50, 60, 70, 80, 100):
        v = []; z = []; ww = []
        for sgn in (1, -1):
            yy_, xx_ = Y0 + sgn * ny * t / PX, X0 + sgn * nx * t / PX; good = read(inside, yy_, xx_) > 0.5; v.append(read(big, yy_, xx_)[good]); c, s__ = read(ca, yy_, xx_)[good], read(sa, yy_, xx_)[good]; c0, s0 = read(ca, Y0, X0)[good], read(sa, Y0, X0)[good]; l0 = np.hypot(c0, s0); z.append((c * c0 + s__ * s0) / l0); ww.append(np.hypot(c, s__))
        out[f"acr{t}"] = np.concatenate(v).mean() / zero; out[f"bes{t}"] = np.concatenate(z).sum() / np.concatenate(ww).sum()
    out["crest"] = zero; out["lines"] = crest[(R > np.quantile(R[crest], 0.3))].sum() / (nd.zoom(q, UP, order=0, grid_mode=True, mode="nearest").sum() * PX / 1000.0)
    return out


if __name__ == "__main__":
    zone = sys.argv[1]; res = [(a.split("=")[0], [one(p, zone) for p in a.split("=")[1].split(",")]) for a in sys.argv[2:]]
    names = list(res[0][1][0])
    for block in (["turn40", "turn80", "turn120", "turn200", "wave40", "wave80", "wave120", "wave200"], ["str80", "str120", "str200", "keeps40", "keeps80", "keeps120", "keeps200", "crest", "lines"], [f"acr{t}" for t in (15, 20, 25, 30, 40, 50, 60, 70, 80, 100)], [f"bes{t}" for t in (20, 25, 30, 40, 50, 60, 70, 80, 100)]):
        print(f"{zone:14s}" + "".join(f"{b:>9s}" for b in block))
        for name, r in res:
            v = np.array([[x[b] for b in block] for x in r]); print(f"{name:14s}" + "".join(f"{u:9.2f}" for u in v.mean(0)))
            if name.startswith("published"): print(f"{'   sd':14s}" + "".join(f"{u:9.2f}" for u in v.std(0, ddof=1)))
