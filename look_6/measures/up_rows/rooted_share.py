"""rooted_share.py NAME=PICTURE ... : number 8 of rooted.py (share of the length of the fine lines above height 120, 1.4 times the mean, that is tied to a larger vessel) and number 0 (the same above 90), picture by picture, with four digits."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rooted import numbers, G
for a in sys.argv[1:]:
    n, f = a.split("=", 1); v = numbers(G(f)); print(f"{n:12s} above 120: {v[8]:.4f}   above 90: {v[0]:.4f}", flush=True)
