"""First look at real exports, native pixels doubled. ROSE tiles go to the restricted folder only."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
OPEN = S / "design/judging_instrument/work"
RESTRICTED = S / "restricted/_sheets/judging_instrument"
def grey(p):
    im = Image.open(p)
    if im.mode in ("RGBA", "RGB", "P", "LA"):
        im = im.convert("RGB")
        a = np.asarray(im).astype(float)
        return a
    return np.asarray(im).astype(float)
def sheet(tiles, cols, out, scale=2):
    hs = [t[1].shape[0] * scale for t in tiles]; ws = [t[1].shape[1] * scale for t in tiles]
    h, w = max(hs) + 16, max(ws) + 4
    rows = (len(tiles) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * w, rows * h), (30, 30, 60))
    d = ImageDraw.Draw(canvas)
    for i, (name, a) in enumerate(tiles):
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im = im.resize((a.shape[1] * scale, a.shape[0] * scale), Image.NEAREST)
        x, y = (i % cols) * w, (i // cols) * h
        canvas.paste(im, (x, y + 14)); d.text((x + 2, y + 1), name, fill=(255, 255, 0))
    canvas.save(out); print("wrote", out, canvas.size)
R = S / "restricted/rose/unpacked/ROSE/ROSE-1"
which = sys.argv[1]
if which == "rose":
    t = []
    for n in ("03", "11"):
        t += [(f"SVC train {n}", grey(R / f"SVC/train/img/{n}.tif")), (f"DVC train {n}", grey(R / f"DVC/train/img/{n}.tif")), (f"SVC_DVC train {n}", grey(R / f"SVC_DVC/train/img/{n}.png"))]
    sheet(t, 3, RESTRICTED / "peek_rose.png")
elif which == "edmond":
    E = S / "data/behcet_control_edmond/unpacked/Control"
    t = []
    for n in ("<name of a scan removed>", "<name of a scan removed>"):
        t += [(f"sup {n}", grey(E / f"Superficial PNG/{n}.png")), (f"deep {n}", grey(E / f"Deep PNG/{n}.png"))]
    sheet(t, 2, OPEN / "peek_edmond.png")
elif which == "octagon":
    O = S / "data/octagon/unpacked/OCTAGON2.0/health_labeled/10-19/3/ojo derecho"
    t = [(n, grey(O / f"{n}.tif")) for n in ("angio3superf", "angio3prof", "angio6superf", "angio6prof")]
    sheet(t, 2, OPEN / "peek_octagon.png")
elif which == "aroma":
    t = []
    for field in ("3x3", "6x6"):
        d = [x for x in sorted((S / "data/aroma/unpacked/AROMA_test").iterdir()) if x.is_dir() and field in x.name][0]
        for key in ("SuperficialAngioEnface__", "DeepAngioEnfaceProjectionRemoved__", "RetinaAngioEnface__"):
            f = [x for x in d.iterdir() if ("sn0000_" + key) in x.name][0]
            t.append((f"{field} {key[:20]}", grey(f)))
    sheet(t, 3, OPEN / "peek_aroma.png", scale=1)
elif which == "giarratano":
    G = S / "data/giarratano_edinburgh/unpacked"
    t = []
    for n in (1, 2, 3, 22, 40):
        t += [(f"img {n}", grey(G / f"original_images/{n}.tif")), (f"seg {n}", 255.0 * (np.asarray(Image.open(G / f"segmented_images/{n}.png").convert("L")) > 0))]
    sheet(t, 4, OPEN / "peek_giarratano.png", scale=4)
