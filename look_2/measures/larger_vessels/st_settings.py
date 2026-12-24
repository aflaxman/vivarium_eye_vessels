import json, os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
from search15 import split15
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
d = json.load(open(f"{L}/design23.json")); za = json.load(open(f"{L}/za.json"))["za"]; p, c = split15(d, za)
p = {k: (list(v) if isinstance(v, tuple) else v) for k, v in p.items()}
json.dump({"p": p, "c": c}, open("/dev/shm/look2/za_split.json", "w"))
S = {"base": {}, "k30": {"side_tree_keep_um": 30.0}, "noaim": {"side_tree_rim_ends": 0.5, "side_tree_aim_deg": 0.0}, "steep": {"side_tree_fill_leave": 70.0}, "k30_noaim": {"side_tree_keep_um": 30.0, "side_tree_rim_ends": 0.5, "side_tree_aim_deg": 0.0}, "k30_noaim_steep": {"side_tree_keep_um": 30.0, "side_tree_rim_ends": 0.5, "side_tree_aim_deg": 0.0, "side_tree_fill_leave": 70.0}, "k40_noaim_steep": {"side_tree_keep_um": 40.0, "side_tree_rim_ends": 0.5, "side_tree_aim_deg": 0.0, "side_tree_fill_leave": 70.0}}
json.dump({n: {**p, **v} for n, v in S.items()}, open("/dev/shm/look2/st1.json", "w"), indent=0)
print({k: v for k, v in p.items() if k.startswith("side_tree")})
