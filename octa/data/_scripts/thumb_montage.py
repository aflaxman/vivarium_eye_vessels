"""Small montage of thumbnails for a quick visual check (a working aid, not a deliverable).

usage: thumb_montage.py OUT.png THUMB_PX COLUMNS PATH[::LABEL] [PATH[::LABEL] ...]
"""
import sys

from PIL import Image, ImageDraw


def main() -> None:
    out, size, columns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    items = [a.split("::") if "::" in a else [a, ""] for a in sys.argv[4:]]
    rows = (len(items) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * (size + 4), rows * (size + 16)), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    for index, (path, label) in enumerate(items):
        image = Image.open(path).convert("RGB").resize((size, size), Image.BOX)
        x, y = (index % columns) * (size + 4), (index // columns) * (size + 16)
        canvas.paste(image, (x, y))
        draw.text((x + 2, y + size + 2), label, fill=(0, 0, 0))
    canvas.save(out)


if __name__ == "__main__":
    main()
