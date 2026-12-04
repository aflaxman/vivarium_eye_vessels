import numpy as np, json
from PIL import Image
import measure as M
res = M.build(2001, (2.0, 0.0), 1.0, 0.7)
t = res["t"]; net = M.chan_network(t)
box = (1.5, -0.5, 2.5, 0.5)
tiles = []
for k in range(4):
    for name, pick in (("cap<10", (net == k) & (t["d_um"] < 10)), ("all", net == k)):
        pic = M.raster(t, pick, box)
        faces = M.loops(pic)
        big = faces[faces >= 300]
        print(k, name, "loops", len(faces), "mean", faces.mean().round(0) if len(faces) else None, "median", np.median(faces) if len(faces) else None,
              "enclosed share", (faces.sum() / pic.size).round(3), "| >=300um2:", len(big), big.mean().round(0) if len(big) else None)
        if name == "all":
            tiles.append(Image.fromarray((pic * 255).astype(np.uint8)).resize((500, 500), Image.LANCZOS))
sheet = Image.new("L", (4 * 506, 500), 128)
for k, tile in enumerate(tiles): sheet.paste(tile, (k * 506, 0))
sheet.save("cache/dbg_loops.png")
# degree statistics of the superficial mesh (label 1, not drawn)
a, b = t["a"], t["b"]
for bed in (1, 2, 3):
    pick = (t["bed"] == bed) & (t["role"] != 0) & M.in_square(t, (2.0, 0.0), 1.0)
    seg = M.vessel_segments(t, (t["bed"] == bed) & (t["role"] != 0))
    ins = (abs(seg["x"] - 2.0) < 0.5) & (abs(seg["y"]) < 0.5)
    n = len(t["x"]); deg = np.bincount(np.r_[a[(t["bed"] == bed) & (t["role"] != 0)], b[(t["bed"] == bed) & (t["role"] != 0)]], minlength=n)
    inside_nodes = (abs(t["x"] - 2.0) < 0.5) & (abs(t["y"]) < 0.5)
    print("bed", bed, "segments/mm2", ins.sum(), "mean length um", (1e3 * seg["length"][ins].mean()).round(1), "junction degrees", {d: int(((deg == d) & inside_nodes).sum()) for d in (1, 3, 4, 5, 6)})
