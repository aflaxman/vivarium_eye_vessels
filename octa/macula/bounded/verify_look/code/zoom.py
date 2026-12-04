"""A closer look: one window of one eye under some variants, side by side, at full size.

    py.sh code/zoom.py SEED CX CY HALF VARIANT[,VARIANT...] [NAME]   -> work/looking/zoom_SEED_NAME.png
"""
import sys

from common import TITLE, WORK, load_nodes, load_static
from draw import grid, panel, titled

seed, cx, cy, half = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
names = sys.argv[5].split(",")
tag = sys.argv[6] if len(sys.argv) > 6 else f"{cx:g}_{cy:g}_{half:g}"
static = load_static(seed)
px = 1568 // len(names) - 6
tiles = [titled(panel([(load_nodes(seed, n), False)], static, (cx, cy), half, 0.2 if half <= 0.8 else 0.5, px=px), f"eye {seed}  {TITLE[n]}") for n in names]
out = WORK / "looking" / f"zoom_{seed}_{tag}.png"
grid(tiles, len(names)).save(out, optimize=True)
print(out)
