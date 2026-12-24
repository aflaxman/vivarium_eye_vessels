"""empty.py: the rule of whole lines on beds without a line, without a piece."""
import traceback

import numpy as np
import test_retina_lines as T

np.seterr(all="raise")
for name, (given, *_) in getattr(T, "NO_LINES", {}).items():
    print(name)
from vivarium_eye_vessels.retina import lines

rule = T.numbers(lumen_along=0.15, lumen_tie=0.7)
for title, call in {
    "nothing stands": lambda: T.laid(T.banks_of(T.LOW_ARTERY, T.HIGH_VEIN), rule, stands=T.nowhere),
    "no bank": lambda: T.laid(T.banks_of(), rule, stands=T.nowhere),
    "a capillary from a tip": lambda: T.bed_of_the_tissue(rule=rule),
}.items():
    try:
        bed = call()
        print(title, "well", len(bed.a), bed.counts["strands"])
    except Exception:
        print(title)
        traceback.print_exc(limit=-3)
