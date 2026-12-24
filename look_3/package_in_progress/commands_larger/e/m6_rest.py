"""Point 6, last part. What line_wander reads on scans at rest (motion 0), which is the size of its own noise: root mean square over the scans, the
largest single number, and the largest mean over the scans of one field; of the exports as they are and sent through the size of a printed figure.
m6_rest.py SEEDS NAME [...] (NAME: a network of /dev/shm/larger_f/camera/nets)"""
from common import *
from m6_print import printed, read

seeds, names = range(1, int(sys.argv[1]) + 1), sys.argv[2:]
for preset in ("plex_3mm", "plex_3mm_matched"):
    kept = {}
    for name in names:
        scene = scene_of(load(name), presets.PRESETS[preset])
        for seed in seeds:
            image = acq.acquire(scene, seed, Acquisition(motion=0.0), ["superficial"]).images["superficial"]
            kept.setdefault("as it is", {}).setdefault(name, []).append(read(image))
            kept.setdefault("printed", {}).setdefault(name, []).append(read(printed(image)))
    for way, by_field in kept.items():
        rows = np.concatenate([np.array(rows) for rows in by_field.values()])
        size = np.sqrt((rows**2).mean(axis=0)).round(3)
        means = np.abs([np.mean(rows, axis=0) for rows in by_field.values()])
        near, far = [0, 1, 5, 6], slice(None)
        print(
            f"{preset}, {way}, {len(rows)} scans of {', '.join(names)}: root mean square along {size[:5]} across {size[5:]}; a single scan up to "
            f"{np.abs(rows[:, near]).max():.3f} for rows one and two apart and {np.abs(rows[:, far]).max():.3f} up to five; the mean over the {len(seeds)} "
            f"scans of a field up to {means[:, near].max():.3f} and {means.max():.3f}",
            flush=True,
        )
