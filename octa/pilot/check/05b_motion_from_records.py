"""How much of a thin-volume picture is displaced against its label? From the colleague's records.

    /opt/vev/bin/python -I -B 05b_motion_from_records.py

A motion event of this instrument displaces `hold` scan lines of one of the two merged volumes by
`offset_um`; the picture is the mean of the two volumes, the label is drawn in the geometry of the eye.
Per acquisition: scan lines (of 2 x 304) displaced by 1 px or more and by 3 px or more, the largest
displacement, blinks, doubling. Also for the picture-plane instrument: largest displacement of each volume.
Writes out/motion.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import checklib as cl  # noqa: E402

rows = []
for seed in cl.SEEDS:
    for a in range(cl.ACQUISITIONS):
        sample = f"e{seed}_a{a}"
        r = cl.record("mesh_physics_svc", sample)
        lines1 = lines3 = 0
        largest = 0.0
        blink = 0
        for volume in r["events"]:
            for e in volume:
                if e["kind"] == "blink":
                    blink += int(e.get("width", 0))
                    continue
                size = float(np.hypot(*e.get("offset_um", [0, 0])))
                largest = max(largest, size)
                hold = int(e.get("hold", 0))
                lines1 += hold if size >= cl.UM else 0
                lines3 += hold if size >= 3 * cl.UM else 0
        s = r["strengths"]
        rows.append(dict(sample=sample, clean=r["clean"], motion=s["motion"], lines_1px=lines1, lines_3px=lines3, largest_um=largest, blink_lines=blink,
                         doubling_um=s["doubling_um"], removal=r["preset"]["removal"], defocus_um=s["defocus_um"], shadows=s["shadows"], noise=s["noise"]))
e_rows = []
for seed in cl.SEEDS:
    for a in range(cl.ACQUISITIONS):
        sample = f"e{seed}_a{a}"
        r = cl.record("mesh_export_svc", sample)
        e0, e1 = r["events"]
        e_rows.append(dict(sample=sample, first_px=e0["largest_shift_quarter_px"] / 4, second_px=e1["largest_shift_quarter_px"] / 4, first_breaks=e0["breaks"], second_breaks=e1["breaks"],
                           lines=e0["lines"] + e1["lines"], blink_scans=e0["blink_scans"] + e1["blink_scans"]))
cl.write_json(cl.OUT / "motion.json", dict(physics=rows, export=e_rows))
n = len(rows)
l1 = np.array([r["lines_1px"] for r in rows]); l3 = np.array([r["lines_3px"] for r in rows]); big = np.array([r["largest_um"] for r in rows])
print(f"thin-volume instrument, {n} acquisitions (the same draw for every network):")
print(f"  clean (no noise, no artifact): {sum(r['clean'] for r in rows)}")
print(f"  no motion event at all: {int((big == 0).sum())}; some scan line displaced by 1 px or more: {int((l1 > 0).sum())}; by 3 px or more: {int((l3 > 0).sum())}; by 10 px (99 um) or more: {int((big >= 10 * cl.UM).sum())}")
print(f"  scan lines displaced by 1 px or more (of 608 = 2 volumes x 304): median {np.median(l1):.0f}, mean {l1.mean():.1f}, 90th percentile {np.percentile(l1, 90):.0f}, largest {l1.max()}")
print(f"  acquisitions with 20 lines or more displaced by 3 px or more: {int((l3 >= 20).sum())}: {[r['sample'] for r in rows if r['lines_3px'] >= 20]}")
print(f"  largest displacement: median of those with motion {np.median(big[big > 0]):.0f} um, 90th percentile {np.percentile(big[big > 0], 90):.0f} um, largest {big.max():.0f} um")
print(f"  share of all scan lines displaced by 1 px or more: {l1.sum() / (608 * n):.4f}; by 3 px or more: {l3.sum() / (608 * n):.4f}")
print(f"  second volume misregistered as a whole (doubling): {sum(r['doubling_um'] > 0 for r in rows)}; blinks: {sum(r['blink_lines'] > 0 for r in rows)}; projection removal none: {sum(r['removal'] == 'none' for r in rows)}; "
      f"defocus: {sum(r['defocus_um'] > 0 for r in rows)}; shadows: {sum(r['shadows'] > 0 for r in rows)}")
f = np.array([r["first_px"] for r in e_rows]); s2 = np.array([r["second_px"] for r in e_rows])
print(f"picture-plane instrument, {len(e_rows)} acquisitions:")
print(f"  first volume displaced (labels follow): {int((f > 0).sum())}, by 1 px or more {int((f >= 1).sum())}, largest {f.max():.2f} px; second volume displaced (labels do not follow): {int((s2 > 0).sum())}, by 1 px or more {int((s2 >= 1).sum())}, largest {s2.max():.2f} px")
print(f"  volumes that differ by 1 px or more somewhere (first or second displaced by 1 px or more): {int(((f >= 1) | (s2 >= 1)).sum())}; white lines in {sum(r['lines'] > 0 for r in e_rows)}; blinks in {sum(r['blink_scans'] > 0 for r in e_rows)}")
