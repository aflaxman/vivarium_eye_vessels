"""Deep pictures of saved networks under named cameras: python deep_take.py OUT_FOLDER NAME=CAMERA.json[,CAMERA.json...] -- NET.pkl ...  (cameras: places over the settings h6; slabs.deep.top as um above the rule)"""
import pickle
from whole_camera import *
from PIL import Image
from numbers14 import as_print
import deep_noise4 as dn
out = Path(sys.argv[1]); out.mkdir(exist_ok=True); cut = sys.argv.index("--")
for net in sys.argv[cut + 1 :]:
    made = pickle.load(open(net, "rb")); e = Path(net).stem.rsplit("_", 1)[1]
    for g in sys.argv[2:cut]:
        n, files = g.split("=", 1); s = dict(dn.BASE)
        for f in files.split(","):
            s.update(json.loads(Path(f).read_text()))
        if not isinstance(s["slabs.deep.top"], (list, tuple)):
            s["slabs.deep.top"] = ("ZEISS_IPL", -s["slabs.deep.top"]); s["noise.1.top"] = s["slabs.deep.top"]
        Image.fromarray(as_print(pictures(made, camera_of(s), 7100 + int(e), ("deep",))["deep"])).save(out / f"{n}_{e}.png")
