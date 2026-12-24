"""Point 2. Of the pixels that the labels call visible, and of policy_all, how many are black in the exported picture: nominal scans, by preset and
slab. m2_black.py SEEDS PRESET[,PRESET] EYE [...]"""
from common import *

for name in sys.argv[2].split(","):
    device = presets.PRESETS[name]
    everything = {}
    for eye in sys.argv[3:]:
        scene = scene_of(load(f"{eye}_f3"), device)
        for seed in range(1, int(sys.argv[1]) + 1):
            shot = acq.acquire(scene, seed, Acquisition())
            made = lab.labels(scene, shot)
            row = {}
            for slab, img in shot.images.items():
                marked = made[f"visible_{slab}"]
                row[slab] = (marked.mean(), np.mean(img[marked] == 0), np.mean(img[marked] < 16), np.mean(img == 0))
            marked = made["policy_all"]
            row["policy_all"] = (marked.mean(), np.mean(shot.images["superficial"][marked] == 0), np.mean(shot.images["superficial"][marked] < 16), 0.0)
            for part, numbers in row.items():
                everything.setdefault(part, []).append(numbers)
            print(name, eye, seed, {part: np.round(numbers, 3).tolist() for part, numbers in row.items()}, flush=True)
    for part, rows in everything.items():
        rows = np.array(rows)
        print(f"  {name}, {part}: median of {len(rows)} scans: marks {np.median(rows[:, 0]):.3f} of the pixels, {np.median(rows[:, 1]):.3f} of them black ({rows[:, 1].min():.3f} to {rows[:, 1].max():.3f}), {np.median(rows[:, 2]):.3f} below grey 16; of the whole picture {np.median(rows[:, 3]):.3f} black", flush=True)
