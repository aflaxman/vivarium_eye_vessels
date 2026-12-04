"""For looking and for the sheets: the harness's own pictures (AngioVue 3 mm, form VL, the first acquisition,
superficial slab; simulated, no real picture) of U beside B* for one eye, three times enlarged.

    python code/octa_look.py SEED [SEED ...]   -> sheets/octa_SEED.png
"""
import sys

from PIL import Image, ImageDraw, ImageFont

from common import HERE, WORK

PICTURES = WORK / "octa" / "out" / "pictures"
for seed in sys.argv[1:]:
    tiles = []
    for name, title in (("U", "U unchanged"), ("Bs", "B* bound with a slack of 0.3")):
        picture = Image.open(PICTURES / f"{name}_eye{seed}_3mm__as_it_is__angiovue_3mm__VL__cv0.6__b0.32__s1.png").convert("L")
        big = picture.resize((picture.size[0] * 3 - picture.size[0] * 3 % 2, picture.size[1] * 3 - picture.size[1] * 3 % 2), Image.BICUBIC).resize((776, 776), Image.LANCZOS)
        tile = Image.new("RGB", (776, 806), "white")
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 17)
        except OSError:
            font = ImageFont.load_default()
        ImageDraw.Draw(tile).text((6, 5), f"eye {seed}, simulated OCTA (harness, AngioVue 3 mm, VL): {title}", fill="black", font=font)
        tile.paste(big.convert("RGB"), (0, 30))
        tiles.append(tile)
    sheet = Image.new("RGB", (776 * 2 + 8, 806), "white")
    sheet.paste(tiles[0], (0, 0))
    sheet.paste(tiles[1], (784, 0))
    sheet.save(HERE / "sheets" / f"octa_{seed}.png", optimize=True)
    print(seed, picture.size, sheet.size)
