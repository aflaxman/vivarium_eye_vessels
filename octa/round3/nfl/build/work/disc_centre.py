"""disc_centre.py SEED [DX DY] -> "cx cy" of the centre of the nerve head of the eye (plus a shift)."""
import sys
from plan import eye_plan
t = eye_plan(int(sys.argv[1]))["traits"]
dx, dy = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0.0, 0.0)
print(repr(float(t["disc"][0]) + dx), repr(float(t["disc"][1]) + dy))
