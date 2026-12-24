from PIL import Image
P="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/updates/fit_progress/img/v133_"; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/n36/"; D="/dev/shm/look2/"
def whole(src, name): Image.open(src).convert("L").resize((600,600), Image.LANCZOS).save(P+name+".png", optimize=True)
def part(src, name, x, y, side=130):
    im=Image.open(src).convert("L"); assert im.size==(300,300), im.size
    im.crop((x,y,x+side,y+side)).resize((600,600), Image.BICUBIC).save(P+name+".png", optimize=True)
whole("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look10_reader_kit/real/real_1.png","real_1"); whole("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look10_reader_kit/real/real_2.png","real_2")
for e in (114,122): whole(T+f"fit_{e}.png",f"sim_{e}"); whole(T+f"fit_{e}.export.png",f"export_{e}")
part("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look10_reader_kit/real/real_1.png","part_real",30,30); part(D+"chk36/fit_117.png","part_was",30,20); part(D+"nv/m1_117.png","part_now",30,20)
