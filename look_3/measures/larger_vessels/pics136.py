from PIL import Image
P="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/updates/fit_progress/img/v136_"; D="/dev/shm/look2/"; C="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/"
def whole(src, name): Image.open(src).convert("L").resize((600,600), Image.LANCZOS).save(P+name+".png", optimize=True)
whole(C+"controls_deep/sacconi.png","deep_real_1"); whole(C+"controls_deep/singer.png","deep_real_2")
whole(D+"fin/fin_127_deep.png","deep_before"); whole(D+"fin2/fin_127_deep.png","deep_now"); whole(D+"fin2/fin_127_deep.export.png","deep_now_export"); whole(D+"fin2/fin_127.png","upper_now"); whole(D+"fin2/fin_127.export.png","upper_now_export")
for e in (137,133): whole(D+f"fin2/fin_{e}.png",f"upper_{e}")
whole(D+"fin2/fin_137.export.png","upper_137_export")
