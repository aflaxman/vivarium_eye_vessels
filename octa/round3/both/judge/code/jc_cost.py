"""(second agent) Time and peak memory of every build of this stage with the default halo and without the solve, by state and size of field
(rec/build, rec/break, rec/mnet, rec/hold, rec/ref).   python jc_cost.py"""
import glob, json, os
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
SN = {"D": "D delivered", "N": "N removal mended, no bed", "M": "M mended bed after the delivered removal", "A": "A after", "F": "F first, stays", "G": "G first, may go", "H": "H", "R": "A with revive on"}
rows = {}
for kind in ("build/*.json", "break/*.build.json", "mnet/*.build.json", "hold/*.build.json", "ref/*.build.json"):
    for p in sorted(glob.glob(str(J / "rec" / kind))):
        r = json.load(open(p)); st = os.path.basename(p).split("_")[0]
        if abs(r["halo"] - 1.0) > 1e-9 or r.get("flow"):
            continue
        rows.setdefault((r["side"], st), []).append((r["seconds_make"], r["peak_memory_mb"]))
print("| field, mm | state | builds | seconds: mean (least to most) | builds of a 3 mm field over 20 s | peak memory, MB: mean (least to most) |")
print("|---|---|---|---|---|---|")
for (side, st), v in sorted(rows.items(), key=lambda kv: (kv[0][0], "DNMAFGHR".index(kv[0][1]))):
    s, m = np.array([x[0] for x in v]), np.array([x[1] for x in v])
    over = f"{int((s > 20).sum())} of {len(s)}" if side == 3.0 else "-"
    print(f"| {side:g} | {SN[st]} | {len(v)} | {s.mean():.1f} ({s.min():.1f} to {s.max():.1f}) | {over} | {m.mean():.0f} ({m.min():.0f} to {m.max():.0f}) |")
