"""Which step of the drift would give pictures of plex_3mm_matched the rows of the published ones: line_wander at the size of a printed figure and as exported,
nominal scans without events, by step.  m6_steps.py SEEDS STEP[,STEP...] EYE [...]"""
from common import *
from m6_print import printed, read

published = np.array([0.068, 0.085, 0.080, 0.129, 0.127, 0.110, 0.102])
own = without_events(presets.PRESETS["plex_3mm_matched"])
seeds = range(1, int(sys.argv[1]) + 1)
scenes = {}
for step in map(float, sys.argv[2].split(",")):
    rows = {"printed": [], "as exported": []}
    for eye in sys.argv[3:]:
        scene = scenes.setdefault(eye, None) or scene_of(load(f"{eye}_f3"), own)
        object.__setattr__(scene, "preset", with_motion(own, drift_um=step))
        for seed in seeds:
            image = acq.acquire(scene, seed, Acquisition(), ["superficial"]).images["superficial"]
            rows["as exported"].append(read(image))
            rows["printed"].append(read(printed(image)))
    for way, some in rows.items():
        size = np.sqrt((np.array(some) ** 2).mean(axis=0))[[0, 1, 5, 6, 7, 8, 9]]
        print(f"step {step} um, {way}, {len(some)} scans: along {size[:2].round(3)} across {size[2:].round(3)}; over the published: {(size / published).round(2)}", flush=True)
