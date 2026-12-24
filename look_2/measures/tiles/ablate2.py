"""Which vessels make the walls of the larger vessels rough: the net without one group of its vessels at a time.   python ablate2.py SETTINGS EYE,EYE"""
import json, pickle, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
import chain
from calibre import calibre
from PIL import Image
from scipy.spatial import cKDTree
from trunks import trunks
s = json.load(open(sys.argv[1])); eyes = sys.argv[2].split(",")
WIDE = 25.0


def about(made):
    """For every piece: um from its middle to the nearest wall of a vessel of 25 um and more (negative inside), and what it is."""
    nodes, seg, _, _ = made
    xy = nodes[["x", "y"]].to_numpy(); a, b = xy[seg["a"]], xy[seg["b"]]; r = seg["radius"].to_numpy()
    wide = (2000 * r >= WIDE) & seg["kind"].isin([1, 2]).to_numpy()
    mid = 0.5 * (a + b); t = np.linspace(0, 1, 5)[:, None, None]
    p = (a[wide] + t * (b[wide] - a[wide])).reshape(-1, 2); rr = np.tile(r[wide], 5)
    d, k = cKDTree(p).query(mid, k=8)
    return ((d - rr[k]) * 1000).min(1), wide


nets = {e: pickle.loads((HERE / "w9" / f"e{e}_net.pkl").read_bytes()) for e in eyes}
walls = {e: about(m) for e, m in nets.items()}
C = lambda q: q["role"].to_numpy() >= 7
G = {
    "no capillaries": lambda q, d, w: C(q),
    "no bed 1 capillaries": lambda q, d, w: C(q) & (q["bed"] == 1).to_numpy(),
    "no beds 2, 3 and between": lambda q, d, w: C(q) & (q["bed"] >= 2).to_numpy(),
    "no bed 0": lambda q, d, w: C(q) & (q["bed"] == 0).to_numpy(),
    "no branches < 25 um": lambda q, d, w: ~C(q) & ~w,
    "no capillary within 8 um": lambda q, d, w: C(q) & (d < 8),
    "no capillary within 20 um": lambda q, d, w: C(q) & (d < 20),
    "no capillary within 35 um": lambda q, d, w: C(q) & (d < 35),
    "no bed 1 within 20 um": lambda q, d, w: C(q) & (d < 20) & (q["bed"] == 1).to_numpy(),
    "no beds 2.. within 20 um": lambda q, d, w: C(q) & (d < 20) & (q["bed"] >= 2).to_numpy(),
    "no beds 2.. within 35 um": lambda q, d, w: C(q) & (d < 35) & (q["bed"] >= 2).to_numpy(),
    "nothing within 20 um": lambda q, d, w: ~w & (d < 20),
}
print(f"{'':28s} width changes at 25-60, 60-150, 150-400 um | median change of width along, um/mm  (prints 1.29 1.72 1.60 | 9.2)")
for n, rule in G.items():
    rows = []
    for e in eyes:
        nodes, seg, meta, grid = nets[e]; d, w = walls[e]; keep = ~rule(seg, d, w)
        chain.VIA = int(round(s.get("via", 512))); q = "/dev/shm/look/ab2.png"
        Image.fromarray(chain.as_print(chain.scanned((nodes, seg[keep].reset_index(drop=True), meta, grid), s, 77))).save(q)
        _, v, _ = trunks(q); sl = np.array(calibre(q)[1]); rows.append([*v, np.median(np.abs(sl[:, 0])) if sl.ndim == 2 and len(sl) else np.nan])
    v = np.nanmean(rows, axis=0); print(f"{n:28s} {v[0]:5.2f} {v[1]:5.2f} {v[2]:5.2f} | {v[3]:5.1f}", flush=True)
