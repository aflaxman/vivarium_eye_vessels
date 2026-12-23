"""Pictures of kept networks under settings: python on_nets.py NETS OUT_PREFIX SEED EYE,EYE NAME=SETTINGS.json ..."""
import json, pickle, sys
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from PIL import Image
nets, out, seed, eyes = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4].split(",")
for eye in eyes:
    made = pickle.loads((nets / f"{eye}.pkl").read_bytes())
    for g in sys.argv[5:]:
        n, path = g.split("=", 1)
        Image.fromarray(chain.as_print(chain.scanned(made, json.load(open(path)), seed))).save(f"{out}{n}_{eye}.png")
