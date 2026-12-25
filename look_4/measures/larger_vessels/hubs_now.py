"""python hubs_now.py OUT.jpg NAME=PNG ... : the six places where lines gather most of every picture, one row a picture (my own look)"""
import sys; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles"; sys.path[:0]=[T,"/dev/shm/look2"]
import numpy as np
from PIL import Image, ImageDraw
from make_rank_hubs import squares, grey
C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"
ref=grey(C+"/controls_deep/terheyden.png"); A=[a.split("=") for a in sys.argv[2:]]; s=300; S=Image.new("L",(6*(s+6),len(A)*(s+20)),90); d=ImageDraw.Draw(S)
for j,(q,p) in enumerate(A):
    d.text((4,j*(s+20)+4),q,fill=255)
    for i,z in enumerate(squares(p,ref)): S.paste(Image.fromarray(np.ascontiguousarray(z)).resize((s,s),Image.BICUBIC),(i*(s+6),j*(s+20)+18))
S.save(sys.argv[1],quality=90); print(S.size)
