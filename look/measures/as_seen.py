"""Pictures as the readers see them, side by side: python as_seen.py OUT.png PIC PIC"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
from PIL import Image
from uneven import at_the_tissue, grey, reference
ims = [Image.fromarray(at_the_tissue(grey(p), reference)).resize((900, 900), Image.BICUBIC) for p in sys.argv[2:]]
s = Image.new("L", (900 * len(ims) + 10 * (len(ims) - 1), 900), 90)
for k, i in enumerate(ims):
    s.paste(i, (910 * k, 0))
s.save(sys.argv[1]); print(s.size)
