"""net_draw.py OUT NET.pkl X0 Y0 SIDE_MM PX [BEDS=3] : the pieces of a network in a square of the field (X0, Y0: its upper left corner in mm from the field's upper left corner; as pixels of a picture of 3 mm run), drawn with their lumens: capillaries of the deep bed white, its crowns and collecting venules cyan, pieces with a lumen below 6 um grey."""
import pickle, sys
import numpy as np
from PIL import Image, ImageDraw
out, f = sys.argv[1:3]; X0, Y0, side = map(float, sys.argv[3:6]); px = int(sys.argv[6]); nd, sg, meta, grid = pickle.load(open(f, "rb")); cx, cy = meta["field"]["centre"]; x, y = nd["x"].to_numpy() - cx + 1.5 - X0, 1.5 - (nd["y"].to_numpy() - cy) - Y0; k = px / side
im = Image.new("RGB", (px, px)); d = ImageDraw.Draw(im); a, b, bed, role, r = (sg[c].to_numpy() for c in ("a", "b", "bed", "role", "radius")); near = (np.minimum(x[a], x[b]) < side) & (np.maximum(x[a], x[b]) > 0) & (np.minimum(y[a], y[b]) < side) & (np.maximum(y[a], y[b]) > 0)
for i in np.flatnonzero(near & (bed == 3)):
    c = (90, 220, 255) if role[i] != 7 else (255, 255, 255) if r[i] >= .003 else (150, 150, 150); d.line((x[a[i]] * k, y[a[i]] * k, x[b[i]] * k, y[b[i]] * k), fill=c, width=max(1, int(round(2 * r[i] * k))))
im.save(out)
