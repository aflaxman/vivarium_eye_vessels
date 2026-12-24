"""The deep picture with both beds, with the intermediate alone and with the deep one alone: python only_bed.py EYE OUT.png"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import *
import greys2
e = int(sys.argv[1]); base = json.loads(Path(__file__).with_name("deep_centre_4.json").read_text()); net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); rule, cam, dip = split(base); new, said = relaid(net, e, stars=True, sight=0.9, **rule); new = patched(dipped(new, e, dip), e, 0.16, 0.9); nd, sg, meta, grid = new; out = []
z = nd["depth"].to_numpy(float); a = sg["a"].to_numpy(); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); r = np.hypot(x[a], y[a])
for q in (1, 2, 3):
    k = (sg["bed"] == q) & (sg["role"] == 7) & (r > 0.7) & (r < 1.4); print("bed", q, "depth um", np.round(1000 * np.percentile(z[a[k]], [5, 25, 50, 75, 95])), "lumen um", np.round(2000 * np.percentile(sg["radius"].to_numpy(float)[k], [5, 50, 95]), 1))
for name, k in (("both", np.ones(len(sg), bool)), ("without the intermediate", ~((sg["bed"] == 2) & sg["role"].isin((2, 3, 7)))), ("without the deep", ~((sg["bed"] == 3)))):
    d.nets[e] = (nd, sg[np.asarray(k)].reset_index(drop=True), meta, grid); p = picture(e, cam, 5); out.append(p); q = np.asarray(p, float); yy, xx = np.mgrid[:300, :300]; ok = np.hypot(yy - 150, xx - 150) > 75; print(name, "mean grey", round(q[ok].mean(), 1), "share over 100", round((q[ok] > 100).mean(), 3))
S = np.full((600, 1816), 255, np.uint8)
for i, p in enumerate(out):
    S[:, 608 * i : 608 * i + 600] = np.asarray(Image.fromarray(p).resize((600, 600), Image.BICUBIC))
Image.fromarray(S).save(sys.argv[2])
