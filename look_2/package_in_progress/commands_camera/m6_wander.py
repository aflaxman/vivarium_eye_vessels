"""Point 6. line_wander of superficial pictures of plex_3mm_matched, fields with side trees, nominal scans without events: of the exports as they are, and of
the same sent through the size of a printed figure (1,024, then 333, then 300 pixels); with drift_even 0 (the preset) and with 0.28 and 0.5; at rest, scan by
scan and as means over four scans, under this preset and under plex_3mm. m6_wander.py SEEDS EYE [...]"""
from common import *
from PIL import Image

from vivarium_eye_vessels.vnv.octa_measures import line_wander


def printed(image):
    big = Image.fromarray(image).resize((1024, 1024), Image.BICUBIC)
    return np.asarray(big.resize((333, 333), Image.BICUBIC).resize((300, 300), Image.LANCZOS))


def read(image):
    rows = line_wander(image)
    return np.concatenate([rows["along_px"], rows["across_px"]])


def rms(rows):
    rows = np.array(rows)
    return np.round(np.sign(rows.mean(axis=0)) * np.sqrt((rows**2).mean(axis=0)), 3)


seeds, eyes = range(1, int(sys.argv[1]) + 1), sys.argv[2:]
print("the evidence, four published pictures: along 0.068 0.085; across 0.080 0.129 0.127 0.110 0.102")
own = without_events(presets.PRESETS["plex_3mm_matched"])
kinds = {"even 0": own, "even 0.28": with_motion(own, drift_even=0.28), "even 0.5": with_motion(own, drift_even=0.5)}
found = {(kind, way): [] for kind in kinds for way in ("as it is", "printed")}
columns = {"as it is": [], "printed": []}
rest = {}
for eye in eyes:
    scene = scene_of(load(f"{eye}_f3"), own)
    for kind, device in kinds.items():
        object.__setattr__(scene, "preset", device)
        for seed in seeds:
            image = acq.acquire(scene, seed, Acquisition(), ["superficial"]).images["superficial"]
            found[kind, "as it is"].append(read(image))
            found[kind, "printed"].append(read(printed(image)))
            if kind == "even 0":
                columns["as it is"].append(read(image.T))
                columns["printed"].append(read(printed(image).T))
    for name in ("plex_3mm", "plex_3mm_matched"):
        still = scene_of(load(f"{eye}_f3"), presets.PRESETS[name])
        rest[name, eye] = [
            read(acq.acquire(still, seed, Acquisition(motion=0.0), ["superficial"]).images["superficial"])
            for seed in range(1, 5)
        ]
for (kind, way), rows in found.items():
    numbers = rms(rows)
    print(f"{kind:10s} {way:9s} {len(rows)} scans of {len(eyes)} eyes: along {numbers[:5]} across {numbers[5:]}; sd between scans {np.std(rows, axis=0)[[0, 1, 5, 6]].round(3)}")
for way, rows in columns.items():
    print(f"the columns of the same pictures, {way}: along {rms(rows)[:5]} across {rms(rows)[5:]}")
for name in ("plex_3mm", "plex_3mm_matched"):
    single = np.abs(np.concatenate([rest[name, eye] for eye in eyes])).reshape(-1, 2, 5)
    means = np.abs(np.array([np.mean(rest[name, eye], axis=0) for eye in eyes])).reshape(-1, 2, 5)
    print(f"at rest, {name}: single scans up to {single[:, :, :2].max():.3f} for rows one and two apart and {single.max():.3f} for rows up to five; "
          f"means over four scans of an eye up to {means[:, :, :2].max():.3f} and {means.max():.3f}; by eye, largest single for k 1, 2: {single[:, :, :2].max(axis=(1, 2)).round(3).tolist()}")
