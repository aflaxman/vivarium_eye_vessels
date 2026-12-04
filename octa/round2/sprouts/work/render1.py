import sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import renderlib as RL
import drawlib as D
W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/"
OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
prefix, tag = sys.argv[1], sys.argv[2]
real = sys.argv[3] if len(sys.argv) > 3 else "10-19/1/ojo derecho"
t0 = time.time()
shot = RL.render(prefix, "triton_3mm", seed=1)
print("render s", round(time.time() - t0, 1))
z = 3
def big(a):
    return Image.fromarray(np.kron(np.asarray(a), np.ones((z, z), np.uint8)))
def realim(kind):
    with Image.open(OCTA + f"data/octagon/unpacked/OCTAGON2.0/health_labeled/{real}/angio3{kind}.tif") as im:
        return np.asarray(im.convert("L"))
lab = RL.render_label(prefix, "triton_3mm", seed=1)
top = D.row([D.label(big(shot.images["superficial"]), "simulated, superficial by Triton depth rule"), D.label(big(realim("superf")), "real (OCTAGON), superficial"), D.label(big(lab.images["superficial"]), "simulated, beds 0+1 by label")])
bot = D.row([D.label(big(shot.images["deep"]), "simulated, deep by Triton depth rule"), D.label(big(realim("prof")), "real (OCTAGON), deep"), D.label(big(lab.images["deep"]), "simulated, beds 2+3 by label")])
top.save(W + f"look/inst_{tag}_sup.png")
bot.save(W + f"look/inst_{tag}_deep.png")
