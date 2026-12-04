"""Draw the enclosed loops of one bed in the 1 mm window at (2, 0): closed ones coloured by size, open ones dark red."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/anatomy_code")
import netlib as nl
prefix, out, bed = sys.argv[1], sys.argv[2], int(sys.argv[3])
net = nl.load("x", Path(prefix).name, Path(prefix))
side = 1.0
box = (2.0 - side / 2, -side / 2, 2.0 + side / 2, side / 2)
px = 0.001
chosen = (net.bed == bed) & ~net.tree
lines = nl.raster(net, chosen, box, px, half_width=0.75 * px)
labels, count = ndimage.label(~lines)
border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
area = np.bincount(labels.ravel(), minlength=count + 1) * px * px * 1e6
img = np.zeros(lines.shape + (3,), np.uint8)
closed = np.ones(count + 1, bool); closed[border] = False; closed[0] = False
shade = np.clip(60 + 190 * np.sqrt(area / 20000.0), 60, 250).astype(np.uint8)
img[..., 1] = np.where(closed[labels], shade[labels], 0)
img[..., 0] = np.where(~closed[labels] & (labels > 0), 120, 0)
img[lines] = (255, 255, 255)
Image.fromarray(img[::-1]).save(out)
print("closed share", float((closed[labels]).mean()), "loops", int(closed.sum()), "mean um2", float(area[closed].mean()), "largest open", float(area[~closed][1:].max()) if (~closed).sum() > 1 else None)
