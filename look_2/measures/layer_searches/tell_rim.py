"""Cells about the dark middle of the pictures of a folder: python tell_rim.py FOLDER"""
import sys, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
from rim_cells import *
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
real = np.mean([cells(G(R + p)) for p in ("look10_reader_kit/real/real_1.png", "look10_reader_kit/real/real_2.png", "controls_19/terheyden.png", "controls_19/zheng.png")], 0); show = lambda n, v: print(f"{n:16s}" + " | ".join(f"{v[5 * i]:5.1f} {v[5 * i + 1]:6.0f} {v[5 * i + 2]:4.2f} {v[5 * i + 3]:+5.2f} {v[5 * i + 4]:.2f}" for i in range(3))); show("published", real); kinds = {}
for p in sorted(Path(sys.argv[1]).glob("*.png")):
    n, e = p.stem.rsplit("_", 1); kinds.setdefault(n, []).append(cells(G(p)))
for n, v in kinds.items():
    show(f"{n} ({len(v)})", np.mean(v, 0))
