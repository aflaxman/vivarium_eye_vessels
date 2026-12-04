import numpy as np, collections
import assemble as A, overlap, tissue as T
from beds import ROLE_NAMES
box = (-1.5, -1.5, 1.5, 1.5)
one = overlap.keys(A.make(2001, (0.0, 0.0), 3.0, 0.5), box)
two = overlap.keys(A.make(2001, (0.0, 0.0), 6.0, 0.5), box)
only1 = [k for k in one if k not in two]; only2 = [k for k in two if k not in one]
print(len(only1), len(only2))
c = collections.Counter((int(k[5]), ROLE_NAMES[int(k[6])]) for k in only1); print(c)
xy = np.array([[0.5 * (k[0] + k[1]), 0.5 * (k[2] + k[3])] for k in only1])
print("distance from the fovea of the differing pieces: pct", np.percentile(np.hypot(xy[:, 0], xy[:, 1]), [5, 50, 95]).round(2), "max |x| or |y| pct", np.percentile(np.abs(xy).max(axis=1), [5, 50, 95]).round(2))
# rounds needed by the thinning
pts, marks = T.candidates(2001, 41101, (-2, -2, 2, 2), 6 * 430 * 1.25)
r = np.full(len(pts), np.sqrt(0.62 / 430))
for rounds in (3, 4, 5, 6, 8, 12):
    print("rounds", rounds, "kept", T.settle(pts, marks, r, rounds).sum())
