import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"); sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
from check14 import *
from greys2 import at_the_tissue
C = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"; P = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/updates/fit_progress/img/v131_"
g = lambda p: np.asarray(Image.open(p).convert("L")); ref = g(C + "/controls_19/terheyden.png"); crop = lambda p: Image.fromarray(at_the_tissue(g(p), ref)[85:215, 85:215]).resize((520, 520), Image.BICUBIC)
for n, p in (("real_1", C + "/look10_reader_kit/real/real_1.png"), ("real_2", C + "/look10_reader_kit/real/real_2.png"), ("all_2004", "/dev/shm/look2/which/all_2004.png"), ("only_2004", "/dev/shm/look2/which/no23_2004.png"), ("all_2001", "/dev/shm/look2/which/all_2001.png"), ("only_2001", "/dev/shm/look2/which/no23_2001.png")):
    crop(p).save(P + n + ".png", optimize=True)
made = pickle.load(open(NETS / "as_pushed_2004.pkl", "rb")); q = presets.preset("plex_3mm_matched", motion=dataclasses.replace(presets.PRESETS["plex_3mm_matched"].motion, event_rate=0.0)); raw = pictured(made, q, 9004); print(raw.shape); n = raw.shape[0]; a, b = int(n * 85 / 300), int(n * 215 / 300); Image.fromarray(raw[a:b, a:b]).resize((520, 520), Image.BICUBIC).save(P + "export_2004.png", optimize=True)
