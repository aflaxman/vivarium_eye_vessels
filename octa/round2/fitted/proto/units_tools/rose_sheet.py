"""Step 2: the model's slabs beside ROSE-1 slabs at the same scale (3 x 3 mm, 304 pixels).

Run with ``python -I``. The sheet shows ROSE images: it may be written under
.../octa/restricted/_sheets/ only, and the script refuses any other place.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

tiles_dir, rose_root, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
subjects = sys.argv[4].split(",")
if "restricted/_sheets" not in str(out.resolve()):
    raise SystemExit("A sheet that shows ROSE images is written under restricted/_sheets only.")
size, pad, head = 400, 8, 26


def rose(slab: str, subject: str) -> Image.Image:
    directory = rose_root / "ROSE-1" / slab / "test" / "img"
    path = next(p for p in sorted(directory.iterdir()) if p.stem == subject)
    return Image.open(path).convert("L")


columns = [("model: superficial | deep bed alone", Image.open(tiles_dir / "model_superficial.png"), Image.open(tiles_dir / "model_deep.png")),
           ("model: superficial | intermediate + deep", Image.open(tiles_dir / "model_superficial.png"), Image.open(tiles_dir / "model_deep_complex.png"))]
columns += [(f"ROSE-1 test {s}: SVC | DVC (RTVue XR Avanti)", rose("SVC", s), rose("DVC", s)) for s in subjects]
canvas = Image.new("L", (len(columns) * (size + pad) + pad, 2 * (size + head) + pad + 20), 255)
draw = ImageDraw.Draw(canvas)
for k, (label, top, bottom) in enumerate(columns):
    x = pad + k * (size + pad)
    draw.text((x, 6), label, fill=0)
    canvas.paste(top.resize((size, size), Image.LANCZOS), (x, head))
    draw.text((x, head + size + 6), "deep", fill=0)
    canvas.paste(bottom.resize((size, size), Image.LANCZOS), (x, 2 * head + size))
draw.text((pad, 2 * (size + head) + pad + 2), "RESTRICTED: shows images of the ROSE dataset (Ma et al. 2021). Not for the repository, not for any shared document.", fill=0)
out.parent.mkdir(parents=True, exist_ok=True)
canvas.save(out)
print(canvas.size)
