"""One eye built and scanned: python one.py SETTINGS.json EYE OUT_STEM [seed]  -> OUT_STEM_device.png, OUT_STEM_print.png"""
import json, pickle, sys, time
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
from PIL import Image
s, eye, out = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 77
t = time.time(); chain.VIA = int(round(s.get("via", 512)))
net = Path(out + "_net.pkl")
if net.exists():
    made = pickle.loads(net.read_bytes())
else:
    made = chain.built(eye, s); net.write_bytes(pickle.dumps(made, protocol=5))
raw = chain.scanned(made, s, seed)
Image.fromarray(raw).save(out + "_device.png"); Image.fromarray(chain.as_print(raw)).save(out + "_print.png")
print(eye, raw.shape, f"{time.time() - t:.0f} s", flush=True)
