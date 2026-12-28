"""dark_next.py FROM COUNT [SEEN]: the next COUNT seeds from FROM on whose dark middle of the deep slab would have 1.07 to
1.34 mm^2, by the layers of the eye alone and before anything is grown. PYTHONPATH names the tree of the package.

The area within the line from which the lines of the deep bed begin goes over into that of the dark middle of a finished
picture by a straight line that was fitted on nine eyes (186 to 194). Written again on 28 December 2026 from dark_sizes.py; `check` in the
place of FROM holds it against the five choices that the lost script made."""
import sys

import numpy as np

from vivarium_eye_vessels.retina import bed_params, layers

LOW, HIGH = 1.07, 1.34
DARK = {186: 0.81, 187: 0.96, 188: 0.55, 189: 1.37, 190: 0.93, 191: 1.17, 192: 0.92, 193: 1.01, 194: 0.65}
MADE = {
    197: (197, 198, 201, 203, 205, 206, 207, 212, 215),
    216: (217, 224, 228, 234, 245, 248, 251, 253, 269),
    270: (272, 274, 277, 279, 280, 281, 290, 299, 300),
    301: (302, 303, 304, 305, 308, 310, 317, 334, 339),
    340: (355, 357, 369, 377, 382, 384, 387, 393, 399),
}


def inside(seed: int) -> float:
    """mm^2 within the line from which the lines of the deep bed begin."""
    model = layers.Layers.of_seed(int(seed), params=layers.SIDE_TREE_LAYERS)
    edge = model.inner_edge(model.params["rise_dcp"][2], 0.032)[:, :2]
    r, t = np.hypot(*edge.T), np.arctan2(edge[:, 1], edge[:, 0])
    out = r + 0.045 + 0.13 * np.cos(t) ** 2
    x, y = out * np.cos(t), out * np.sin(t)
    return abs(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))) / 2


SLOPE, ZERO = np.polyfit([inside(e) for e in DARK], list(DARK.values()), 1)


def foretold(seed: int) -> float:
    return SLOPE * inside(seed) + ZERO


def choose(first: int, count: int) -> list[tuple[int, float]]:
    found, seed = [], first
    while len(found) < count:
        size = foretold(seed)
        if LOW <= size <= HIGH:
            found.append((seed, round(size, 3)))
        seed += 1
    return found


if __name__ == "__main__":
    if sys.argv[1] == "check":
        print(f"dark = {SLOPE:.3f} x + {ZERO:.3f}")
        for first, made in MADE.items():
            now = choose(first, 9)
            print(first, "the same" if tuple(s for s, _ in now) == made else "ANOTHER", now)
            for seed in sorted(set(made) ^ {s for s, _ in now}):
                print("   differs:", seed, round(foretold(seed), 3))
        sizes = np.array([foretold(s) for s in range(200)])
        print("0 to 199: in", int(((sizes >= LOW) & (sizes <= HIGH)).sum()), "smaller", int((sizes < LOW).sum()), "larger", int((sizes > HIGH).sum()))
    else:
        for seed, size in choose(int(sys.argv[1]), int(sys.argv[2])):
            print(seed, size)
