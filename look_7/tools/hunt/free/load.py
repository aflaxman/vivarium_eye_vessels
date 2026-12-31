import numpy as np, sys, os
from PIL import Image
R='/dev/shm/d/hunt'
def first():
    return [f'{R}/real/{i:02d}_deep.png' for i in range(1,35)], [f'{R}/made/{i:02d}_deep.png' for i in range(1,25)]
def second():
    return [f'{R}/real/{i:02d}_deep.png' for i in range(35,69)], [f'{R}/made/{i:02d}_deep.png' for i in range(25,49)]
def read(p):
    im=Image.open(p)
    a=np.asarray(im)
    if a.ndim==3: a=a[...,0]
    return a.astype(np.float32)
