"""Is one axis of the picture favoured? In the net away from wide vessels and the dark centre: the
direction of the threads (weighted by how sharp they are), as cos of twice the angle to the rows
(above 0: along the rows), and the share of threads within 22.5 degrees of the rows, of the
columns and of the two diagonals (0.25 each by chance).
    python axes.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from beside import directions
from uneven import grey, PICTURES


def axes(raw, barred=None):
    a, w, ok = directions(raw, barred)
    w = w / w.sum()
    c = float((w * np.cos(2 * a)).sum()); s = float((w * np.sin(2 * a)).sum())
    d = np.degrees(a) % 180
    shares = [float(w[np.minimum(np.abs(d - m), 180 - np.abs(d - m)) <= 22.5].sum()) for m in (0, 90, 45, 135)]
    # by quarter of the field: is it the same everywhere?
    q = []
    n = raw.shape[0] // 2
    for i in (0, 1):
        for j in (0, 1):
            t = (slice(i * n, (i + 1) * n), slice(j * n, (j + 1) * n))
            q.append(float((w[t] * np.cos(2 * a[t])).sum() / w[t].sum()))
    return c, s, shares, q


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    print(" " * 14 + "  cos2a  sin2a |  rows  cols diag1 diag2 | cos2a by quarter")
    for n, p, b in rows:
        c, s, h, q = axes(p, b)
        print(f"{n:14s}{c:7.3f}{s:7.3f} |" + "".join(f"{v:6.3f}" for v in h) + " |" + "".join(f"{v:7.3f}" for v in q))
