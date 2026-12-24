"""A row or two of whole pictures at one scale: python whole_sheet.py OUT COLUMNS SIDE PICS..."""
import sys
from PIL import Image, ImageDraw
out, cols, side = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); pics = sys.argv[4:]
rows = (len(pics) + cols - 1) // cols; sheet = Image.new("L", (cols * (side + 8), rows * (side + 22)), 255); d = ImageDraw.Draw(sheet)
for i, p in enumerate(pics):
    im = Image.open(p).convert("L").resize((side, side), Image.LANCZOS); x, y = (i % cols) * (side + 8), (i // cols) * (side + 22); sheet.paste(im, (x, y + 14)); d.text((x + 2, y + 1), "/".join(p.split("/")[-2:]), fill=0)
sheet.save(out)
