"""under_wide.py NAME=UP_PATTERN,DEEP_PATTERN[:KEYS] ... : what the deep picture shows where the upper one has wide vessels. Wide vessels of the upper picture: places whose grey, taken as the mean over 5 x 5 pixels, is above
1.25 times the 90th hundredth of the picture so smoothed ... (chosen so that they are 2 to 4 % of the picture), more than 0.6 mm from the centre. Read there, beside them (30 to 80 um off) and elsewhere: mean deep grey over the
median deep grey elsewhere, share of black (<= 2), the 95th hundredth over that elsewhere, and how far the mean differs from vessel to vessel (spread over pieces of 0.3 mm)."""
import glob, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
yy, xx = np.mgrid[:300, :300]; far = np.hypot(yy - 149.5, xx - 149.5) > 70; edge = np.zeros((300, 300), bool); edge[4:-4, 4:-4] = True


def one(u, d): return of_pair(*(np.asarray(Image.open(f).convert("L"), float) for f in (u, d)))


def of_pair(u, d):
    s = nd.uniform_filter(u, 5); ok = far & edge
    t = np.percentile(s[ok], 97); wide = (s > t) & ok; wide = nd.binary_opening(wide, np.ones((3, 3))); away = nd.distance_transform_edt(~wide) * 10; other = ok & (away > 120); beside = ok & (away >= 30) & (away < 80)
    m = d[other].mean(); lab = (yy // 30) * 100 + xx // 30; ids = [i for i in np.unique(lab[wide]) if (wide & (lab == i)).sum() > 25]; v = np.array([d[wide & (lab == i)].mean() for i in ids]) / m
    e = np.array([d[other & (lab == i)].mean() for i in np.unique(lab[other]) if (other & (lab == i)).sum() > 300]) / m
    return [d[wide].mean() / m, d[beside].mean() / m, (d[wide] <= 2).mean(), (d[other] <= 2).mean(), np.percentile(d[wide], 95) / np.percentile(d[other], 95), np.percentile(d[wide], 50) / np.median(d[other]), v.std(), np.percentile(v, 90), np.percentile(v, 10), e.std(), wide.mean()]


NAMES = ["grey on / elsewhere", "grey beside / elsewhere", "black on", "black elsewhere", "95th on / elsewhere", "median on / elsewhere", "spread over vessels", "90th vessel", "10th vessel", "spread of squares", "share wide"]
if __name__ == "__main__":
    got = {}
    for a in sys.argv[1:]:
        n, p = a.split("=", 1); p, _, keys = p.partition(":"); up, dp = p.split(","); ks = keys.split(",") if keys else [f.split(up.split("*")[0])[1].split(up.split("*")[1])[0] for f in sorted(glob.glob(up)) if "_deep" not in f]
        got[n] = np.array([one(up.replace("*", k), dp.replace("*", k)) for k in ks])
    print(f"{'':26s}" + "".join(f"{n + ' ' + str(len(v)):>26s}" for n, v in got.items()))
    for j, n in enumerate(NAMES): print(f"{n:26s}" + "".join(f"{np.median(v[:, j]):10.3f} ({np.percentile(v[:, j], 10):5.3f} {np.percentile(v[:, j], 90):5.3f})" for v in got.values()))
