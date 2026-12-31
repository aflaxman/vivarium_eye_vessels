"""match_greys.py SEED OUT PICTURE... : simulated deep pictures whose greys, taken by one rising curve for the whole picture, have the spread of a saved scan's
(another scan for every picture, drawn at random): the curve is read outside 1 mm from the middle. A trial of what gives whole pictures away, and nothing for the package."""
import glob, os, sys
import numpy as np
from PIL import Image
S = "SCRATCH"


def outer(a):
    r, c = np.mgrid[:300, :300]; m = np.hypot(r - 149.5, c - 149.5) > 100; m[:32, :32] = False; m[:4] = m[-4:] = False; m[:, :4] = m[:, -4:] = False; return a[m]


def main():
    rng = np.random.default_rng(int(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    saved = [p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_deep.png")) if "good062" not in p]; order = rng.permutation(len(saved))
    for k, p in enumerate(sys.argv[3:]):
        a = np.asarray(Image.open(p).convert("L")); goal = np.sort(outer(np.asarray(Image.open(saved[order[k % len(saved)]]).convert("L")))).astype(float)
        n = np.bincount(outer(a), minlength=256) / outer(a).size; q = np.cumsum(n) - n / 2; curve = np.maximum.accumulate(np.interp(q, (np.arange(goal.size) + 0.5) / goal.size, goal)); top = np.flatnonzero(n)[-1]
        if top < 255: curve[top:] = np.maximum(curve[top:], curve[top] + (np.arange(top, 256) - top))  # greys that the outer part does not hold go on by the same step
        Image.fromarray(np.clip(np.round(curve[a]), 0, 255).astype(np.uint8)).save(f"{out}/{os.path.basename(p)}")


if __name__ == "__main__": main()
