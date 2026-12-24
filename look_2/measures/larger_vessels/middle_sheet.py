"""Centres of pictures (1.2 mm) at one distribution of greys: python middle_sheet.py OUT COLS NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/dev/shm/look2")
from larger import *
from PIL import Image, ImageDraw
out, cols = sys.argv[1], int(sys.argv[2]); a = sys.argv[3:]; k = 440; rows = -(-len(a) // cols); S = Image.new("L", (cols * (k + 6), rows * (k + 20)), 255); d = ImageDraw.Draw(S)
for i, q in enumerate(a):
    n, f = q.split("=", 1); p = at_the_tissue(G(f), REF); c = p[90:210, 90:210]; S.paste(Image.fromarray(c).resize((k, k), Image.BICUBIC), ((i % cols) * (k + 6), (i // cols) * (k + 20) + 14)); d.text(((i % cols) * (k + 6) + 2, (i // cols) * (k + 20) + 1), n, fill=0)
S.save(out)
