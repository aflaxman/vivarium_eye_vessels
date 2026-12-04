# read-only look at two real open slabs, enlarged (run with -I)
import sys, glob
from PIL import Image
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data"
out = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/units/cache"
d = base + "/octagon/unpacked/OCTAGON2.0/health_labeled/20-29/2/ojo derecho/"
a = Image.open(d + "angio3superf.tif").convert("L")
b = Image.open(d + "angio3prof.tif").convert("L")
print(a.size, b.size)
w = Image.new("L", (a.width * 3 * 2 + 10, a.height * 3), 0)
w.paste(a.resize((a.width * 3, a.height * 3), Image.LANCZOS), (0, 0))
w.paste(b.resize((b.width * 3, b.height * 3), Image.LANCZOS), (a.width * 3 + 10, 0))
w.save(out + "/real_octagon_20_2_od.png")
# AROMA 3 mm
cases = sorted(glob.glob(base + "/aroma/unpacked/AROMA_test/*/"))
n = 0
for c in cases:
    f = glob.glob(c + "*3mmx3mm*_SuperficialAngioEnface__*.png")
    g = glob.glob(c + "*3mmx3mm*_DeepAngioEnfaceProjectionRemoved__*.png")
    if f and g:
        a = Image.open(f[0]).convert("L"); b = Image.open(g[0]).convert("L")
        print(c, a.size)
        w = Image.new("L", (a.width * 3 * 2 + 10, a.height * 3), 0)
        w.paste(a.resize((a.width * 3, a.height * 3), Image.LANCZOS), (0, 0))
        w.paste(b.resize((b.width * 3, b.height * 3), Image.LANCZOS), (a.width * 3 + 10, 0))
        w.save(out + f"/real_aroma_{n}.png")
        n += 1
        if n == 2: break
