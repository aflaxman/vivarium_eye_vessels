"""Crops of pictures enlarged: python zoom_pairs.py OUT.png X0 Y0 SIDE SCALE PIC ...   (px of the 300-px picture; two rows)"""
import sys
from PIL import Image, ImageDraw
out, x0, y0, side, k = sys.argv[1], *(int(v) for v in sys.argv[2:6]); pics = sys.argv[6:]; n = (len(pics) + 1) // 2; w = side * k + 6; sheet = Image.new("L", (n * w, 2 * w), 60)
for i, f in enumerate(pics):
    im = Image.open(f).convert("L"); im = im if im.size == (300, 300) else im.resize((300, 300), Image.BICUBIC); sheet.paste(im.crop((x0, y0, x0 + side, y0 + side)).resize((side * k, side * k), Image.BICUBIC), ((i % n) * w, (i // n) * w))
sheet.save(out); print(sheet.size)
