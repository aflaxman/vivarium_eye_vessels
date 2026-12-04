"""One eye through the copy of the instrument prototype beside a real scan of the same size (3 mm, Topcon Triton).

Rows: superficial slab, deep slab. Columns: the network with every capillary drawn, slabs cut by bed label
(beds 0+1, beds 2+3: the cut that fits OCTAGON, note of the coordinator of 07:30); the same after the crude loss
of renderlib.crude_loss; a real scan (OCTAGON); the network with slabs by the published depth rule of the device
on the layer file. No motion lines are drawn (strength "motion" 0).
All at one scale: 320 pixels on 3 mm, shown three times enlarged."""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import renderlib as RL
import drawlib as D
OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
prefix, real, out = sys.argv[1], sys.argv[2], sys.argv[3]
z = int(sys.argv[4]) if len(sys.argv) > 4 else 3
def big(a):
    return Image.fromarray(np.kron(np.asarray(a), np.ones((z, z), np.uint8)))
def realim(kind):
    with Image.open(OCTA + f"data/octagon/unpacked/OCTAGON2.0/health_labeled/{real}/angio3{kind}.tif") as im:
        return np.asarray(im.convert("L"))
QUIET = {"motion": 0.0}  # no motion lines in pictures on which patterns are compared (note of the coordinator, 07:30)
full = RL.render_label(prefix, "triton_3mm", seed=1, strengths=QUIET)
lost = RL.render_label(prefix, "triton_3mm", seed=1, lose=True, strengths=QUIET)
rule = RL.render(prefix, "triton_3mm", seed=1, strengths=QUIET)
rows = []
for slab, kind, word, held in (("superficial", "superf", "superficial", "beds 0 and 1"), ("deep", "prof", "deep", "beds 2 and 3")):
    rows.append(D.row([
        D.label(big(full.images[slab]), f"simulated {word} ({held}, cut by label): every capillary"),
        D.label(big(lost.images[slab]), f"simulated {word} ({held}): after the crude loss of half the capillary length"),
        D.label(big(realim(kind)), f"real {word} (OCTAGON, healthy, {real.split('/')[0]} years)"),
        D.label(big(rule.images[slab]), f"simulated {word}: every capillary, slab by the published depth rule"),
    ]))
D.column(rows).save(out)
print("saved", out)
