"""rows_sheet.py OUT.png TIMES ROW ... : a sheet of rows of pictures; ROW = file,file,file. For my own look only where real saved scans are among them."""
import sys
from PIL import Image
out, times = sys.argv[1], float(sys.argv[2]); rows = [[Image.open(f).convert("L") for f in r.split(",")] for r in sys.argv[3:]]
w = max(sum(round(im.width * times) + 8 for im in r) for r in rows); h = sum(max(round(im.height * times) for im in r) + 8 for r in rows); sheet = Image.new("L", (w, h), 90); y = 0
for r in rows:
    x = 0
    for im in r: a = im.resize((round(im.width * times), round(im.height * times)), Image.BICUBIC); sheet.paste(a, (x, y)); x += a.width + 8
    y += max(round(im.height * times) for im in r) + 8
sheet.save(out); print(sheet.size)
