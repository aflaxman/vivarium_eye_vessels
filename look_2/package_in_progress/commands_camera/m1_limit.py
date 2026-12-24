"""Point 1, why: how far the likeness of two neighbouring rows has to fall below its running median to count as a break (line_events of
vnv/octa_measures.py: six robust standard deviations of the falls of the picture, and 0.15 at the least), with the drift and without it, on nominal
scans without events. m1_limit.py SCANS EYE [...]"""
from common import *
from scipy import ndimage

from vivarium_eye_vessels.vnv.octa_measures import robust_sd

own = without_events(presets.PRESETS["plex_3mm_matched"])
for eye in sys.argv[2:]:
    scene = scene_of(load(f"{eye}_f3"), own)
    for kind, device in (("drift", own), ("no drift", with_motion(own, drift_um=0.0))):
        object.__setattr__(scene, "preset", device)
        limits = []
        for seed in range(1, int(sys.argv[1]) + 1):
            g = acq.acquire(scene, seed, Acquisition(), ["superficial"]).images["superficial"].astype(float)
            corr = np.array([np.corrcoef(g[i], g[i + 1])[0, 1] for i in range(len(g) - 1)])
            drop = ndimage.median_filter(corr, size=13, mode="nearest") - corr
            limits.append(max(6.0 * robust_sd(drop), 0.15))
        print(f"eye {eye}, {kind}: a fall counts from {np.median(limits):.2f} on ({min(limits):.2f} to {max(limits):.2f}, {len(limits)} scans)", flush=True)
