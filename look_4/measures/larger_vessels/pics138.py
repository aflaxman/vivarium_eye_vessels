"""Pictures of the page, version 138: whole upper-layer pictures of the first two of the nine fresh eyes with their exports, the two real ones."""
from PIL import Image
N="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"; P=N+"updates/fit_progress/img/v138_"; K=N+"capillary_look/look10_reader_kit/real/"; D="/dev/shm/look2/pk5p/"
for n,f in {"up_186":D+"pk_186.png","up_187":D+"pk_187.png","up_186_export":D+"pk_186.export.png","up_187_export":D+"pk_187.export.png","up_real_1":K+"real_1.png","up_real_2":K+"real_2.png"}.items():
    im=Image.open(f).convert("L"); print(n,im.size); im.resize((600,600),Image.LANCZOS).save(P+n+".png",optimize=True)
