"""e1: follow every way to its last cell. On the lattice of the deep bed: the end cells of ways (cells of a line
where a way ends because a branch is there: flow.ends), and whether the traced line stands on a bank of a vein there.
Own method: the skeleton cells that lie in flow.ends are grouped (8-neighbours); a group is one arrival of a way at a crown;
it is 'joined' if some cell of its line within 3 cells carries a foot on a vein, else 'short'."""
from kit import *
from scipy import ndimage
import skimage.morphology as morph

def ground(call):
    """What _found_lines makes for a kept call of lay: skeleton, flow, traced lines."""
    kept = {}
    true_t, true_s, true_c, true_f = lines._traced, lines.skeletonize, lines._cut_before_the_vessels, downhill.towards_the_feet
    def f(*a): out = true_f(*a); kept["flow"] = out; return out
    def s(a): out = true_s(a); kept["mask"], kept["line"] = a.copy(), out.copy(); return out
    def c(key, line, grid, banks, walls, rule):
        out = true_c(key, line, grid, banks, walls, rule); kept.update(open=out[0].copy(), stands=out[1].copy(), grid=grid, banks=banks, walls=walls); return out
    def t(*a): out = true_t(*a); kept["traced"] = copy.deepcopy(out); return out
    lines._traced, lines.skeletonize, lines._cut_before_the_vessels, downhill.towards_the_feet = t, s, c, f
    try:
        kept["bed"] = lines.lay(**call)
    finally:
        lines._traced, lines.skeletonize, lines._cut_before_the_vessels, downhill.towards_the_feet = true_t, true_s, true_c, true_f
    return kept

def said(name, k, saved):
    x0, x1, y0, y1 = saved; g, banks, t = k["grid"], k["banks"], k["traced"]
    X, Y = g.centres(); inside = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    vein = banks.vtype == lines.VEIN
    # the axis of a crown as places every 1 um on its pieces
    hangs = np.flatnonzero(vein & (banks.parent >= 0)); p = banks.parent[hangs]
    s = np.linspace(0, 1, 11)[:, None]
    axis = np.column_stack([((1 - s) * banks.x[hangs] + s * banks.x[p]).ravel(), ((1 - s) * banks.y[hangs] + s * banks.y[p]).ravel()])
    axis = cKDTree(axis)
    # ends of the traced lines
    n = len(t.x); deg = np.bincount(np.r_[t.a, t.b], minlength=n)
    ins = (t.x > x0) & (t.x < x1) & (t.y > y0) & (t.y < y1)
    foot_vein = (t.foot >= 0) & vein[np.maximum(t.foot, 0)]
    open_end = (deg == 1) & (t.foot < 0)
    d, _ = axis.query(np.column_stack([t.x, t.y]))
    stand, near = foot_vein & ins, open_end & ins & (d < 0.02)
    out = dict(stand=int(stand.sum()), short=int(near.sum()))
    line = f"{name:34s} lines standing on a crown {stand.sum():4d}, ends in the open within 20 um of its axis {near.sum():4d} -> {100*stand.sum()/max(stand.sum()+near.sum(),1):.0f} % stand; axis to those ends, median {1e3*np.median(d[near]) if near.any() else np.nan:.1f} um"
    if "flow" in k:
        ends = k["flow"].ends & k["line"] & inside
        lab, count = ndimage.label(ends, np.ones((3, 3)))
        # a group is joined where a cell of the line within 3 cells of it is cut at a vein
        cut = (k["stands"] >= 0) & vein[np.maximum(k["stands"], 0)] & k["line"]
        by = ndimage.binary_dilation(cut, np.ones((3, 3)), iterations=1)
        joined = np.unique(lab[by & ends]); joined = joined[joined > 0]
        out.update(arrivals=int(count), joined=len(joined))
        line += f"; arrivals of ways at a crown {count}, cut at its wall {len(joined)} ({100*len(joined)/max(count,1):.0f} %)"
    print(line, flush=True)
    return out

if __name__ == "__main__":
    for keep in sys.argv[1:]:
        b0 = pickle.load(open(f"{HOME}/out/{keep}.pkl", "rb"))
        b, (given, bed) = deep(b0)
        r = given["banks"].radius[given["banks"].vtype == 2]
        print(keep, "saved", np.round(b.saved, 3), "| radius of the nodes of the crowns (um): least, median, most", np.round(1e3 * np.percentile(r, [0, 50, 100]), 2), "| lumen of the eye", round(1e3 * b.lumen, 2), flush=True)
        k = ground(given)
        same = all(np.array_equal(getattr(k["bed"], n), getattr(bed, n)) for n in ("x", "y", "a", "b", "radius"))
        print("   the bed laid again is the same:", same)
        said("ways as they are (2 cells)", k, b.saved)
        for n in (1, 0):
            with EndsWithin(n): said(f"ways that end within {n} cells", ground(given), b.saved)
        said("no ways (ridges)", ground({**given, "ways": None}), b.saved)
