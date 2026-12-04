"""Cut a region out of a sheet for a close look: python -I crop.py IN OUT left top width height [zoom]."""
import sys

from PIL import Image

src, out, left, top, width, height = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
zoom = int(sys.argv[7]) if len(sys.argv) > 7 else 1
picture = Image.open(src).crop((left, top, left + width, top + height))
if zoom > 1:
    picture = picture.resize((width * zoom, height * zoom), Image.NEAREST)
picture.save(out)
print(out, picture.size)
