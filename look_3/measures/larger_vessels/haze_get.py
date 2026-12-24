"""helper"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
def get(p):
    im=Image.open(p).convert("L"); q=np.asarray(im if im.size==(300,300) else im.resize((300,300),Image.BICUBIC),float); return q
