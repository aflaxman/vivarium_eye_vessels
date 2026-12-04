"""Row titles for the designer's sheet of simulated regions beside real hand tracings.
Real: Giarratano regions of the development part (open data). No restricted picture."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

N = Path(sys.argv[1])
source = Image.open(N / "octa/round2/lobules/sheets/regions_6001_after_loss_beside_tracings.png").convert("L")
half = source.height // 2
HEAD = 58
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
sheet = Image.new("RGB", (source.width, source.height + 2 * HEAD), "#ffffff")
draw = ImageDraw.Draw(sheet)
rows = [
    ("Simulated: design 'lobules', eye 6001, after a crude loss of capillaries (five 0.9 mm regions)", source.crop((0, 0, source.width, half))),
    ("Real: hand tracings of every visible vessel in five 0.9 mm regions (Giarratano 2020, development part)", source.crop((0, half, source.width, source.height))),
]
y = 0
for title, picture in rows:
    draw.text((10, y + 12), title, fill="#191919", font=font)
    sheet.paste(picture, (0, y + HEAD))
    y += HEAD + picture.height
sheet.save(N / "octa/updates/tracings_lobules.png")
print(sheet.size)
