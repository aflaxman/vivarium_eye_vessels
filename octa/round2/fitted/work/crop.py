"""Crop of a picture, enlarged: crop.py IN OUT x0 y0 w h k"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("L")
x0, y0, w, h, k = (int(v) for v in sys.argv[3:8])
im.crop((x0, y0, x0 + w, y0 + h)).resize((w * k, h * k), Image.BICUBIC).save(sys.argv[2])
print(im.size)
