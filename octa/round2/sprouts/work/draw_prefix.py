"""Draw the beds of a saved network: python draw_prefix.py PREFIX OUT.png cx cy side [beds]"""
import sys, json
import pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import drawlib as D
prefix, out, cx, cy, side = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
nodes = pd.read_parquet(prefix + "_nodes.parquet"); seg = pd.read_parquet(prefix + "_segments.parquet")
px = int(sys.argv[6]) if len(sys.argv) > 6 else 1000
panels = [D.label(D.draw_bed(nodes, seg, b, (cx, cy), side, px, trees=t, colour=True), n) for b, t, n in (((1,), True, "superficial + trees"), ((2,), False, "intermediate"), ((3,), False, "deep"))]
D.row(panels).save(out)
