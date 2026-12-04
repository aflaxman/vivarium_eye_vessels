"""Contact sheet of matrix pictures (simulated only): python -I -B sheet.py OUT.png TITLE GLOB [GLOB ...] [--cols N] [--size PX]"""
import glob, sys
from pathlib import Path
from PIL import Image, ImageDraw
args = sys.argv[1:]
cols = int(args[args.index("--cols") + 1]) if "--cols" in args else 4
size = int(args[args.index("--size") + 1]) if "--size" in args else 300
args = [a for i, a in enumerate(args) if a not in ("--cols", "--size") and (i == 0 or args[i - 1] not in ("--cols", "--size"))]
out, title, patterns = args[0], args[1], args[2:]
files = [f for p in patterns for f in sorted(glob.glob(p))]
rows = (len(files) + cols - 1) // cols
sheet = Image.new("L", (cols * (size + 6) + 6, rows * (size + 22) + 26), 255)
draw = ImageDraw.Draw(sheet)
draw.text((6, 6), title, fill=0)
for k, f in enumerate(files):
    im = Image.open(f).convert("L").resize((size, size), Image.BILINEAR)
    x, y = 6 + (k % cols) * (size + 6), 26 + (k // cols) * (size + 22)
    sheet.paste(im, (x, y))
    parts = Path(f).stem.split("__")
    draw.text((x, y + size + 4), " ".join(parts[1:3] + parts[5:])[:52], fill=0)
sheet.save(out)
print(out, len(files), "tiles")
