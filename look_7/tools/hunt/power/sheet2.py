"""sheet2.py OUT SCALE SIDE COLS GAIN INTERP file:x0:y0 ...   crops at places of their own; GAIN multiplies the grey; INTERP nearest|cubic"""
import sys, numpy as np
from PIL import Image, ImageDraw
out, scale, side, cols, gain, it = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
fs = sys.argv[7:]
w = side * scale + 6
rows = (len(fs) + cols - 1) // cols
S = Image.new('L', (cols * w, rows * (w + 12)), 128); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    f, x0, y0 = f.split(':'); x0, y0 = int(x0), int(y0)
    a = np.asarray(Image.open('/dev/shm/d/hunt/' + f + '.png')).astype(float)[y0:y0 + side, x0:x0 + side]
    a = Image.fromarray((a * gain).clip(0, 255).astype(np.uint8)).resize((side * scale, side * scale), Image.BICUBIC if it == 'cubic' else Image.NEAREST)
    r, c = divmod(i, cols); S.paste(a, (c * w, r * (w + 12) + 12)); d.text((c * w + 2, r * (w + 12)), '%s %d %d' % (f, x0, y0), fill=255)
S.save(out); print(S.size)
