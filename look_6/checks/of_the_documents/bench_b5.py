"""bench_b5.py PRESET ... : B5 of docs/validation.md, 7.3, the widening of a wide vessel by Otsu's threshold, without speckle, as the preset shows a picture, and with nothing taken away by the display."""
import dataclasses, sys
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import QUIET, Acquisition
from vivarium_eye_vessels.octa.scene import FLAT_DEPTHS_UM, build_scene
from vivarium_eye_vessels.octa.surfaces import flat
from vivarium_eye_vessels.vnv import octa_measures as om
FLAT = flat(FLAT_DEPTHS_UM); CORE = Acquisition(background=0.0, tails=0.0, motion=0.0)
def renderer(device, scan, slab):
    def render(nodes, segments, meta, seed):
        made = build_scene(nodes, segments, meta, FLAT, device(meta)); shot = acquire(made, seed, scan, [slab])
        return {"picture": shot.images[slab], "linear": shot.linear[slab]}
    return render
for name in sys.argv[1:]:
    of = lambda meta: PRESETS[name]
    for what, scan in (("without speckle", QUIET), ("with speckle", CORE), ("nothing taken away", dataclasses.replace(CORE, processing=0.0))):
        print(name, what, round(om.yao_widening(renderer(of, scan, "superficial"), seed=1)["otsu_widening_all_um"], 2), flush=True)
