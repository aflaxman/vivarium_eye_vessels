"""Experiment: which Triton-kind pictures already carry 8 x 8 JPEG blocks, and what does one more round trip at
quality 75 change? (python -I -B jpeg_history.py)

Block measure on the native grid: mean step across the lines where 8 x 8 blocks meet over the mean step elsewhere
(1.00 = no blocks). Second measure: how many of the 64 DCT coefficients of a block are exact multiples of the
quality-75 step (a picture that was compressed with these tables sits on that lattice)."""
import io, json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.fft import dctn
W = Path(__file__).resolve().parent.parent
scan = json.load(open(W / "real_scan.json"))

def grey(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("L")).copy()

def rt(a):
    b = io.BytesIO(); Image.fromarray(a, "L").save(b, "JPEG", quality=75); b.seek(0)
    with Image.open(b) as im:
        return np.asarray(im.convert("L")).copy(), [im.quantization[0][i] for i in range(64)]

def blocks(a, period=8):
    out = []
    for axis in (0, 1):
        d = np.abs(np.diff(a.astype(float), axis=axis)).mean(axis=1 - axis)
        edge = (np.arange(len(d)) + 1) % period == 0
        out.append(d[edge].mean() / d[~edge].mean())
    return float(np.mean(out))

def on_lattice(a, table):
    """Share of DCT coefficients (of 8 x 8 blocks from the origin) within 0.3 of a multiple of the quantiser step."""
    n = a.shape[0] // 8 * 8
    x = a[:n, :n].astype(float) - 128.0
    b = x.reshape(n // 8, 8, n // 8, 8).transpose(0, 2, 1, 3)
    c = dctn(b, axes=(2, 3), norm="ortho")
    q = np.array(table, float).reshape(8, 8)  # Pillow returns the table in zigzag order; undo below
    return c, q

ZIGZAG = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63]

def lattice_share(a, table_zigzag):
    q = np.zeros(64); q[ZIGZAG] = table_zigzag; q = q.reshape(8, 8)
    n = a.shape[0] // 8 * 8
    x = a[:n, :n].astype(float) - 128.0
    c = dctn(x.reshape(n // 8, 8, n // 8, 8).transpose(0, 2, 1, 3), axes=(2, 3), norm="ortho")
    r = c / q
    return float((np.abs(r - np.round(r)) < 0.15).mean())

_, table = rt(np.zeros((16, 16), np.uint8))
with Image.open([e["path"] for e in scan["octagon"] if e["format"] == "JPEG"][0]) as im:
    file_table = [im.quantization[0][i] for i in range(64)]
print("quality-75 luminance table of Pillow equals the table of the OCTAGON JPEG files:", table == file_table)
rows = {"real JPEG": [], "real TIFF": []}
for e in scan["octagon"]:
    a = grey(e["path"]); b, _ = rt(a)
    rows["real " + e["format"]].append((blocks(a), lattice_share(a, table), np.abs(b.astype(float) - a).mean(), np.abs(b.astype(float) - a).max(), blocks(b)))
for proto in ("physics", "export"):
    rows[proto + " triton (raw)"] = []
    for p in sorted(glob.glob(str(W / "raw" / f"{proto}_*_triton_*.png")) + glob.glob(str(W / "test" / f"{proto}_*_triton_*.png"))):
        a = grey(p); b, _ = rt(a)
        rows[proto + " triton (raw)"].append((blocks(a), lattice_share(a, table), np.abs(b.astype(float) - a).mean(), np.abs(b.astype(float) - a).max(), blocks(b)))
print(f"{'group':24s} {'n':>3s} {'blocks':>8s} {'on the Q75 lattice':>20s} {'change by one more round trip: mean, max':>42s} {'blocks after':>13s}")
for name, v in rows.items():
    if v:
        v = np.array(v)
        print(f"{name:24s} {len(v):3d} {v[:, 0].mean():8.3f} {v[:, 1].mean():20.3f} {v[:, 2].mean():30.2f} {v[:, 3].max():10.0f} {v[:, 4].mean():13.3f}")

print()
print("share of DCT coefficients on the quality-75 lattice: smallest to largest per group; and after one round trip")
groups = {"real OCTAGON JPEG": [e["path"] for e in scan["octagon"] if e["format"] == "JPEG"], "real OCTAGON TIFF": [e["path"] for e in scan["octagon"] if e["format"] == "TIFF"],
          "physics triton (raw)": sorted(glob.glob(str(W / "raw" / "physics_*_triton_*.png"))), "export triton (raw)": sorted(glob.glob(str(W / "raw" / "export_*_triton_*.png")) + glob.glob(str(W / "test" / "export_*_triton_*.png"))),
          "real AROMA Good (PNG)": [a[s]["path"] for a in scan["aroma"] if (a["grades"] or {}).get("N") == "Good" for s in ("superficial", "deep")],
          "physics plex (raw)": sorted(glob.glob(str(W / "raw" / "physics_*_plex_*.png"))), "export plex (raw)": sorted(glob.glob(str(W / "test" / "export_*_plex_*.png")))}
for name, paths in groups.items():
    if not paths:
        continue
    before = [lattice_share(grey(p), table) for p in paths]
    after = [lattice_share(rt(grey(p))[0], table) for p in paths]
    print(f"{name:24s} n {len(paths):3d}  as it is {min(before):.3f} to {max(before):.3f}   after one round trip {min(after):.3f} to {max(after):.3f}")
