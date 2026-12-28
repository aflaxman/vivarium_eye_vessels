"""old_cut.py STORED.json : the numbers of cam_fit2.py for the published pairs as they are cut now beside those that a run of 25 December kept of the first cut, picture by picture: how far the two cuts are the same pictures"""
import sys, json
sys.path[:0] = ["SCRATCH/agents/pictures/scripts"]
f = sys.argv[1]; sys.argv = ["x"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
import cam_fit2 as c
P = c.published(); O = json.load(open(f)); Q = np.array(O["published"]); N = O["names"]; assert list(c.N)[:len(N)] == N, "names"
P = P[:, :len(N)]; d = P - Q; sd = np.maximum(Q.std(0, ddof=1), .05 * np.abs(Q.mean(0)) + .01)
print("numbers", len(N)); print("picture, root mean square of the difference over the spread between the four, greatest")
for i, n in enumerate(("sacconi", "singer", "terheyden", "zheng")):
    z = d[i] / sd; o = np.argsort(-np.abs(np.nan_to_num(z)))[:5]; print(f"{n:10s} {np.sqrt(np.nanmean(z**2)):.3f}   " + ", ".join(f"{N[j]} {Q[i, j]:.3f}->{P[i, j]:.3f}" for j in o))
j = N.index("ghost corr"); print("ghost corr: kept", Q[:, j].round(3), "now", P[:, j].round(3))
