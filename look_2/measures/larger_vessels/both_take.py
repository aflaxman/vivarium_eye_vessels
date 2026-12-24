"""Both pictures of nets of both.py: python both_take.py DESIGN.json OUT NET.pkl ..."""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from both import *
import dataclasses, search14
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(exist_ok=True); x = {n: v[1] for n, v in design["vary"].items()}; up, uc = split15(design, x); _, dc = deep_numbers()
    dc = dict(dc)
    if not isinstance(dc["slabs.deep.top"], (list, tuple)): dc["slabs.deep.top"] = ("ZEISS_IPL", -dc["slabs.deep.top"])
    dc["noise.1.top"] = dc["slabs.deep.top"]
    for f in sys.argv[3:]:
        n = Path(f).stem; e = n.rsplit("_", 1)[1]; made = pickle.load(open(f, "rb"))
        for slab, cam in (("superficial", search14.camera(uc)), ("deep", camera_of(dc))):
            pic = acquire.acquire(scene_of(made, cam), 7000 + int(e), Acquisition(), slabs=(slab,)).images[slab]; Image.fromarray(pic).save(out / f"{n}_{slab}.export.png"); Image.fromarray(as_print(pic)).save(out / f"{n}_{slab}.png")
        print(n, flush=True)
