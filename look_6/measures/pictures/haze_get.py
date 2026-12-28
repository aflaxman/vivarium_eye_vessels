"""helper"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
C="SCRATCH/real"
yy,xx=np.mgrid[:300,:300]; OK=(np.hypot(yy-150,xx-150)>75)&~((yy<45)&(xx<45))
def get(p):
    im=Image.open(p).convert("L"); q=np.asarray(im if im.size==(300,300) else im.resize((300,300),Image.BICUBIC),float); return q
