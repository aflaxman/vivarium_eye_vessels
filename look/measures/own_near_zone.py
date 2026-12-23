"""The engine's own vessels about the dark centre, every row of the node table, by lumen."""
import pickle
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, sys.argv[1])
from vivarium_eye_vessels.retina import plexus  # noqa: E402

out, half, px = sys.argv[2], 1.2, 760
sheet = Image.new("RGB", (len(sys.argv[3:]) * (px + 8), px), (90, 90, 90))
for k, path in enumerate(sys.argv[3:]):
    with open(path, "rb") as handle:
        eye = pickle.load(handle)
    nodes, state = eye["nodes"], eye["state"]
    scale = float(state["anat"]["eye"]["caliber"])
    x, y, parent = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["parent"].to_numpy()
    um = 2000 * nodes["radius"].to_numpy() / scale
    kind = nodes["vtype"].to_numpy()
    um = np.where(kind == 2, um / float(state["anat"]["eye"]["vein_to_artery"]), um)
    image = Image.new("RGB", (px * 2, px * 2), (12, 12, 14))
    pen = ImageDraw.Draw(image)
    s = px / half

    def at(i):
        return (px + s * x[i], px - s * y[i])

    row = {int(i): n for n, i in enumerate(nodes.index)}
    for n in np.flatnonzero((np.abs(x) < 1.3) & (np.abs(y) < 1.3) & (parent >= 0)):
        m = row[int(parent[n])]
        wide = max(1, int(round(um[n] / 1000 * s)))
        level = 255 if um[n] >= 18 else (190 if um[n] >= 12 else (130 if um[n] >= 9 else 80))
        colour = (level, level // 4, level // 4) if kind[n] == 1 else (level // 4, level // 2, level)
        pen.line([at(m), at(n)], fill=colour, width=wide)
    angle = np.linspace(0, 2 * np.pi, 200)
    r = plexus.avascular_zone_radius(state["anat"], angle)
    pen.line([(px + s * a, px - s * b) for a, b in zip(r * np.cos(angle), r * np.sin(angle))], fill=(230, 220, 60), width=3)
    sheet.paste(image.resize((px, px), Image.LANCZOS), (k * (px + 8), 0))
    d = np.hypot(x, y)
    near = np.interp(np.arctan2(y, x) % (2 * np.pi), angle, r)
    for low, high in ((0, 6), (6, 9), (9, 12), (12, 15), (15, 18), (18, 25), (25, 99)):
        some = (um >= low) & (um < high) & (d - near < 0.35) & (parent >= 0)
        print(path[-12:-4], f"{low}-{high} um: {int(some.sum())} rows within 0.35 mm of the rim; nearest {1000 * (d - near)[(um >= low) & (um < high)].min() if ((um >= low) & (um < high)).any() else float('nan'):.0f} um")
sheet.save(out)
