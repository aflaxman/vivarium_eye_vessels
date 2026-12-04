"""Known answers for tools/spread_stats.py: python -I -B test_spread_stats.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
import spread_stats as ss

rng = np.random.default_rng(0)
n, um = 304, 3000 / 304
checks = []
def scene(blur=0.0, lines=(), level=12.0, zone=6.0):
    base = ndi.gaussian_filter(rng.random((n, n)), 2.0)
    base = 140.0 * (base - base.min()) / (base.max() - base.min())  # a smooth pattern, structure in every direction
    yy, xx = np.mgrid[:n, :n]
    hole = ndi.gaussian_filter((np.hypot(yy - 150, xx - 155) < 26).astype(float), 3.0)  # a zone with a soft rim
    picture = hole * zone + (1.0 - hole) * base + rng.normal(0, 3.0, (n, n))
    if blur:
        picture = ndi.gaussian_filter(picture, blur)
    for r in lines:
        picture[r] += level
    return np.clip(picture, 0, 255)
plain = ss.picture_statistics(scene(), um)
checks.append(("no planted line: no line event in rows or columns", plain["spike_rows"] == 0 and plain["spike_columns"] == 0, (plain["spike_rows"], plain["spike_columns"])))
checks.append(("zone level found (planted 6 grey)", abs(plain["zone_mean"] - 6.0) < 1.0, plain["zone_mean"]))
three = ss.picture_statistics(scene(lines=(40, 120, 250)), um)
checks.append(("three bright rows planted: three row events, no column event", three["spike_rows"] == 3 and three["spike_columns"] == 0, (three["spike_rows"], three["spike_columns"])))
pair = ss.picture_statistics(scene(lines=(60, 61, 200)), um)
checks.append(("a double line and a single one: two row events", pair["spike_rows"] == 2, pair["spike_rows"]))
faint = ss.picture_statistics(scene(lines=(90,), level=1.0), um)
checks.append(("a line of 1 grey level is not counted", faint["spike_rows"] == 0, faint["spike_rows"]))
sharp, soft = ss.picture_statistics(scene(), um), ss.picture_statistics(scene(blur=1.5), um)
checks.append(("blurring lowers sharpness and the high-frequency share", soft["sharpness"] < sharp["sharpness"] and soft["high_frequency"] < sharp["high_frequency"], (round(sharp["sharpness"], 3), round(soft["sharpness"], 3), round(sharp["high_frequency"], 3), round(soft["high_frequency"], 3))))
dark = ss.picture_statistics(scene(zone=0.0), um)
checks.append(("a zone at grey 0 (noise SD 3): about half of its pixels black", 0.35 < dark["zone_share_black"] < 0.65, dark["zone_share_black"]))
for name, ok, value in checks:
    print("PASS" if ok else "FAIL", name, value)
sys.exit(0 if all(ok for _, ok, _ in checks) else 1)
