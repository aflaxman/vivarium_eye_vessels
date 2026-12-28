"""patch_rank.py TREE : feet of unequal draw. The smaller the crown of a foot, the farther it counts, so that strong gatherings take more of the bed."""
import sys
p = sys.argv[1] + "/src/vivarium_eye_vessels/retina/lines.py"
t = open(p).read()


def put(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)


put('''def _downhill(key, fine, banks, beyond, outside, rule):
''', '''def _size_of_the_crown(banks: "Banks") -> np.ndarray:
    """The length (mm) of the crown to which every node belongs, 0 for a node alone."""
    n = len(banks.x)
    has = banks.parent >= 0
    own = np.zeros(n)
    own[has] = np.hypot(
        banks.x[has] - banks.x[banks.parent[has]], banks.y[has] - banks.y[banks.parent[has]]
    )
    root = np.where(has, banks.parent, np.arange(n))
    for _ in range(12):
        root = root[root]
    return np.bincount(root, weights=own, minlength=n)[root]


def _downhill(key, fine, banks, beyond, outside, rule):
''')
put('''    off = r["road"] * _path_to_the_foot(allb)[vein]
''', '''    off = r["road"] * _path_to_the_foot(allb)[vein]
    if r.get("rank", 0.0) > 0.0:
        size = _size_of_the_crown(allb)[vein]
        low, high = r["crown_mm"]
        weak = np.clip((high - size) / (high - low), 0.0, 1.0)
        weak[vein >= len(banks.x)] = 0.5
        off = off + r["rank"] * weak
        root = (banks.parent < 0) & (banks.vtype == VEIN)
        print("   crowns, mm:", np.round(np.sort(_size_of_the_crown(banks)[root]), 2).tolist()[::3], flush=True)
''')
open(p, "w").write(t)
