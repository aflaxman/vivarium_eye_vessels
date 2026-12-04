"""Pixel comparison of my renders (the judging renderer as it stands) with the colleague's stored ones (his frozen copy)."""
import numpy as np
from PIL import Image
from pathlib import Path
T = Path(__file__).resolve().parent.parent.parent
mine, his = T / "verify/work/renders", T / "work/renders"
for rel in ("lobules/triton_3mm/eye6001__T0__loss.png", "lobules/triton_3mm/eye6001__T0__loss__deep.png", "lobules/triton_3mm/eye6001__T6+T3@20__loss.png", "lobules/triton_3mm/eye6001__T6+T3@20__loss__deep.png"):
    a, b = mine / rel, his / rel
    if a.exists() and b.exists():
        x, y = np.asarray(Image.open(a)).astype(int), np.asarray(Image.open(b)).astype(int)
        print(rel, "| pixels that differ:", int((x != y).sum()), "of", x.size, "| largest difference", int(np.abs(x - y).max()))
    else:
        print(rel, "missing", a.exists(), b.exists())
