import sys, numpy as np
from PIL import Image
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
rows=[[C+"/controls_deep/sacconi.png",C+"/controls_deep/singer.png",C+"/controls_deep/terheyden.png"],["fin/fin_123_deep.png","fin/fin_127_deep.png","fin/fin_129_deep.png"],["form2/G0.50_123_deep.png","form2/G0.50_127_deep.png","form2/G0.50_129_deep.png"]]
im=lambda p: np.pad(np.asarray(Image.open(p).convert("L").resize((600,600),Image.BICUBIC)),4,constant_values=255)
Image.fromarray(np.vstack([np.hstack([im(p) for p in r]) for r in rows])).save("pair_sheet.png")
