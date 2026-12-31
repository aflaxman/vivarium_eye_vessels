"""Common: load pictures, AUC, sheets."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw
ROOT = '/dev/shm/d/hunt'
REAL1 = [f'{ROOT}/real/{i:02d}_deep.png' for i in range(1, 35)]
MADE1 = [f'{ROOT}/made/{i:02d}_deep.png' for i in range(1, 25)]
REAL2 = [f'{ROOT}/real/{i:02d}_deep.png' for i in range(35, 69)]
MADE2 = [f'{ROOT}/made/{i:02d}_deep.png' for i in range(25, 49)]

def load(p):
    return np.asarray(Image.open(p).convert('L'), dtype=float)

def auc(real, made):
    """chance that a made picture has the larger number than a real one"""
    r = np.asarray(real, float); m = np.asarray(made, float)
    r = r[np.isfinite(r)]; m = m[np.isfinite(m)]
    d = m[:, None] - r[None, :]
    return float((d > 0).mean() + 0.5 * (d == 0).mean())

def sheet(paths, labels, cols, scale, out, crop=None, fn=None, gap=6):
    ims = []
    for p in paths:
        a = load(p) if isinstance(p, str) else p
        if fn is not None:
            a = fn(a)
        if crop is not None:
            r0, r1, c0, c1 = crop
            a = a[r0:r1, c0:c1]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im = im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.BICUBIC)
        ims.append(im)
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('L', (cols * (w + gap) - gap, rows * (h + gap + 14) - gap), 255)
    d = ImageDraw.Draw(S)
    for k, (im, l) in enumerate(zip(ims, labels)):
        x = (k % cols) * (w + gap); y = (k // cols) * (h + gap + 14)
        d.text((x + 3, y + 1), l, fill=0)
        S.paste(im, (x, y + 14))
    S.save(out)
    return S.size
