from PIL import Image
P="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/updates/fit_progress/img/v134_"; D="/dev/shm/look2/"; T="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/"
def whole(src, name): Image.open(src).convert("L").resize((600,600), Image.LANCZOS).save(P+name+".png", optimize=True)
for e in (2002,2007): whole(D+f"page38/{e}_print.png",f"new_{e}"); whole(D+f"page38/{e}_export.png",f"export_{e}")
for e in (127,128): whole(T+f"h38/h38_{e}.png",f"sim_{e}")
def part(src, name, x, y, side=130): Image.open(src).convert("L").crop((x,y,x+side,y+side)).resize((600,600), Image.BICUBIC).save(P+name+".png", optimize=True)
R="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look10_reader_kit/real/real_1.png"
part(R,"part_real",150,120); part(D+"page38/2002_print.png","part_new",150,120)
