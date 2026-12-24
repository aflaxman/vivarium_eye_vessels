"""The deep picture with its top moved up by so many um: dark middle and vessels by ring, on networks of the forty eyes.  python deep_cut.py OFFSET[,OFFSET...] EYE ..."""
import dataclasses, subprocess, sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2/src_b"]
import numpy as np
from pathlib import Path
from PIL import Image
from vivarium_eye_vessels.octa import presets, scene, surfaces, acquire
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import interchange
q = presets.preset("plex_3mm_matched"); out = Path("/dev/shm/look2/deep"); out.mkdir(exist_ok=True)
for o in (float(v) for v in sys.argv[1].split(",")):
    slabs = dict(q.slabs); slabs["deep"] = dataclasses.replace(slabs["deep"], top=("ZEISS_IPL", -o)); names = []
    cam = presets.preset("plex_3mm_matched", slabs=slabs, motion=dataclasses.replace(q.motion, event_rate=0.0))
    for e in sys.argv[2:]:
        nd, sg, meta, grid = interchange.load(f"/dev/shm/forty/set/networks/e{int(e):05d}_ffovea_p6")
        pic = acquire.acquire(scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), cam, (0.0, 0.0)), 1, Acquisition(), slabs=("deep",)).images["deep"]
        f = out / f"{e}_up{o:g}.png"; Image.fromarray(pic).save(f); names.append(f"{e}_up{o:g}={f}")
    print(f"up by {o:g} um"); print(subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("deep_middle.py")), *names], capture_output=True, text=True).stdout, flush=True)
