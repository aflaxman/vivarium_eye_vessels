"""His measures of the vessels that stand out, rerun by me: share straight, length over chord, width, share within 20 degrees; per circle."""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
recs = [json.loads(l) for l in (HERE / "work" / "measured.jsonl").read_text().splitlines()]
recs = [r for r in recs if "error" not in r and r["slab"] == "superficial" and r["device"] == "triton_3mm"]
def rows(rule=None, real=False, designs=("lobules", "fitted"), eyes=None):
    seen, out = set(), []
    for r in recs:
        if real:
            if r["set"] == "real_triton": out.append(r)
            continue
        if r["set"] not in ("colleague", "mine") or r.get("rule") != rule or r.get("design") not in designs: continue
        if eyes and r["eye"] not in eyes: continue
        k = (r["design"], r["eye"])
        if k in seen: continue
        seen.add(k); out.append(r)
    return out
for name, rs in (("real Triton (36)", rows(real=True)), ("T0, eyes 6001-6004 (8)", rows("T0", eyes=(6001, 6002, 6003, 6004))), ("A, eyes 6001-6004 (8, his pictures)", rows("T6+T3@20", eyes=(6001, 6002, 6003, 6004))), ("T0, all (16)", rows("T0")), ("A, all (12)", rows("T6+T3@20")), ("B, all (12)", rows("T1+T6+T3@20")), ("T6@20 lobules (6)", rows("T6@20", designs=("lobules",)))):
    line = []
    for key, fmt in (("stand_out_share_straight", "{:.2f}"), ("stand_out_length_over_chord_median", "{:.3f}"), ("stand_out_width_um_median", "{:.1f}"), ("stand_out_share_within_20deg", "{:.2f}"), ("stand_out_rms_um_median", "{:.1f}")):
        line.append(key.replace("stand_out_", "") + " " + " / ".join(fmt.format(np.nanmean([r["theirs"]["by_excess"]["4"][c][key] for r in rs])) for c in ("0.60", "0.80", "1.00", "1.20")))
    print(f"{name:36s} " + " | ".join(line))
