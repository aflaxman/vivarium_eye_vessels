"""outline_waves.py NAME=PICTURE ... : the last three numbers of row() of rim_now.py, picture by picture: the outline of the dark middle about "a smooth ellipse-like curve (harmonics 0 to 2)": share of the oval; waves of 3 to 7 a round, um; of 8 to 29, um; and the root of the sum of their squares, um."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from haze_get import get
from rim_now import row
for a in sys.argv[1:]:
    n, f = a.split("=", 1); v = row(get(f))[-3:]; print(f"{n:12s} oval {v[0]:.3f}   3 to 7 a round {v[1]:6.2f} um   8 to 29 {v[2]:6.2f} um   both {np.hypot(v[1], v[2]):6.2f} um", flush=True)
