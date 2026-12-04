"""How many vessels of a grown bed do the courses cut in two (3.2, step 13)? For each of them the middle is swung
to the left of the vessel seen from its first node, so the first node of a GROWN piece decides where it lies.
One small field of the prototype (nothing written; the eye read through a link in the review's own cache)."""
import sys
from pathlib import Path

import numpy as np

import grow

grow.CACHE = Path(sys.argv[1])
import assemble as A  # noqa: E402

out = A.build(6001, (0.6, -0.4), 0.5, 0.4, None, None, None)
geometry = A.courses(out)
links = out["net"].links
pieces = np.bincount(geometry["link"], minlength=len(links["a"]))
net = out["net"]
flat = np.hypot(net.x[links["b"]] - net.x[links["a"]], net.y[links["b"]] - net.y[links["a"]])
for bed, name in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
    grown = (links["bed"] == bed) & (links["role"] != 0)
    cut = grown & (pieces > 1)
    # how far the middle of a cut vessel lies from the middle of its straight line after the swing alone is not kept;
    # the size of the swing is at most sinuous x 1.5 x its length in the plane
    print(f"{name}: vessels that are not drawn {int(grown.sum())}, cut in two or more {int(cut.sum())} ({cut.sum() / grown.sum():.3f}); "
          f"their length in the plane um: median {1e3 * np.median(flat[cut]):.1f}, longest {1e3 * flat[cut].max():.1f}; "
          f"largest swing of a middle (0.05 x 1.5 x length) um: {1e3 * 0.075 * flat[cut].max():.2f}")
