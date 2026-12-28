"""sheet.py OUT.png COLUMNS TIMES A.png B.png ... : pictures side by side, enlarged, their names in the terminal"""
import sys
import numpy as np
from PIL import Image
out, cols, times, files = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4:]
ims = [Image.open(f).convert("L") for f in files]
w = int(300 * times)
rows = -(-len(ims) // cols)
sheet = Image.new("L", (cols * (w + 8) - 8, rows * (w + 8) - 8), 255)
for k, im in enumerate(ims):
    sheet.paste(im.resize((w, w), Image.BICUBIC), ((k % cols) * (w + 8), (k // cols) * (w + 8)))
sheet.save(out)
for r in range(rows): print("row", r + 1, [f.split("/")[-2] + "/" + f.split("/")[-1] for f in files[r * cols:(r + 1) * cols]])
