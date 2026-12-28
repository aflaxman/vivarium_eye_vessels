"""patch_rim.py TREE : near the inner edge the flow runs along it, to the side to which it leans already, so that no comb of rays stands square to the edge."""
import sys
p = sys.argv[1] + "/src/vivarium_eye_vessels/retina/lines.py"
t = open(p).read()
old = '''        take = np.where(into < 0.0, np.maximum(near, inward), near) * into
        dx, dy = dx - take * ex, dy - take * ey
'''
new = '''        keep = 1.0 - np.where(into < 0.0, np.maximum(near, inward), near)
        square = into * keep
        beside = -dx * ey + dy * ex
        along = np.where(beside < 0.0, -1.0, 1.0) * np.sqrt(np.maximum(1.0 - square**2, 0.0))
        share = np.maximum(near, inward) if r.get("side", 0.0) > 0.0 else 0.0
        along = share * along + (1.0 - share) * beside
        dx, dy = square * ex - along * ey, square * ey + along * ex
'''
assert t.count(old) == 1
open(p, "w").write(t.replace(old, new))
