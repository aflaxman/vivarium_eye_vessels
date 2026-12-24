"""Length of the pieces of each bed and role in a trial network between 0.7 and 1.4 mm of the fovea, mm per mm2: python dens.py EYE [NAME=VALUE ...] (changes to deep_centre_4.json)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import *


def dens(net, lo=0.7, hi=1.4):
    nd, sg, *_ = net; x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); L = np.hypot(x[a] - x[b], y[a] - y[b]); r = np.hypot((x[a] + x[b]) / 2, (y[a] + y[b]) / 2); k = (r > lo) & (r < hi); A = np.pi * (hi**2 - lo**2)
    t = pd.DataFrame({"bed": sg["bed"].to_numpy()[k], "role": sg["role"].to_numpy()[k], "L": L[k] / A}); return t.groupby(["bed", "role"])["L"].sum().round(2)


if __name__ == "__main__":
    e = int(sys.argv[1]); base = json.loads(Path(__file__).with_name("deep_centre_4.json").read_text()); base.update({k: float(v) for k, v in (q.split("=") for q in sys.argv[2:])}); net = d.interchange.load(f"/dev/shm/forty/set/networks/e{e:05d}_ffovea_p6"); print("grown", dict(dens(net))); rule, cam, dip = split(base); new, said = relaid(net, e, stars=True, sight=0.9, **rule); print("lines", dict(dens(new)), said)
