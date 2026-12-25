"""Pictures of the fast copy: python fast_pics.py KEPT EYE,EYE X.json NAME OUT"""
import sys; sys.path[:0] = ["/dev/shm/look2"]
import es; from es import *  # noqa: F401,F403
from PIL import Image
folder, eyes, x, name, out = sys.argv[1], sys.argv[2].split(","), json.loads(Path(sys.argv[3]).read_text()), sys.argv[4], Path(sys.argv[5]); out.mkdir(exist_ok=True)
for n, v in (("loss_pow", 1.0), ("grain", 0.0), ("veil_cv", 0.0), ("veil_pow", 1.0)): x.setdefault(n, v)
K = load(folder, eyes); cam = camera_of({**BASE, **places(x)})
for e, k in K.items(): Image.fromarray(k["up"].astype(np.uint8)).save(out / f"{name}_{e}.png"); Image.fromarray(deep_picture(k, x, cam, k["unit"], k["pitch"])).save(out / f"{name}_{e}_deep.png")
