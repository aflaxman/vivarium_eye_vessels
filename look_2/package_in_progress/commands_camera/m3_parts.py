"""Into how many parts the centre lines of the superficial slab fall under a drift, at 1,024 pixels: connected parts of centreline_superficial (8 neighbours),
against the scan at rest. m3_parts.py EYE [...]"""
from common import *
from scipy import ndimage

for eye in sys.argv[1:]:
    device = dataclasses.replace(without_events(presets.PRESETS["plex_3mm_matched"]), export_pixels=1024)
    scene = scene_of(load(f"{eye}_f3"), device)
    for tag, scan, seed in (("rest", Acquisition(motion=0.0), 1), ("drift", Acquisition(), 1), ("drift", Acquisition(), 2)):
        shot = acq.acquire(scene, seed, scan, ["superficial"])
        line = lab.labels(scene, shot, ["superficial"], policies=False)["centreline_superficial"] > 0
        print(f"eye {eye}, 1024 px, {tag} {seed}: {int(line.sum())} pixels in {ndimage.label(line, np.ones((3, 3), int))[1]} parts", flush=True)
