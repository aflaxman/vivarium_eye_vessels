import sys
sys.path.insert(0,"/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
import numpy as np
from PIL import Image
from numbers14 import as_print, grey, R
from uneven import at_the_tissue
ref=grey(str(R/"controls_19"/"terheyden.png"))
e=sys.argv[1]
a=as_print(np.asarray(Image.open(f"/dev/shm/look2/v1/as-it-is_{e}_77.png").convert("L"))); b=as_print(np.asarray(Image.open(f"/dev/shm/look2/v3/free36_{e}_77.png").convert("L"))); r=grey(str(R/"look10_reader_kit/real/real_1.png"))
ims=[at_the_tissue(x,ref).astype(np.uint8) for x in (a,b,r)]
z=3; out=Image.new("L",(3*300*z//1+40,300*z),40)
out=Image.new("L",(3*600+40,600),40)
for i,x in enumerate(ims): out.paste(Image.fromarray(x).resize((600,600),Image.BICUBIC),(i*620,0))
out.save(f"/dev/shm/look2/three_{e}.png")
