"""two_rules.py : two rules of the display on trial, laid over the package's own processed(): "row_along" (um): the offset of a row is taken over a running mean along it of that sigma and not over all of it; "wide" (level V, um): where the picture under a Gaussian of that sigma is above the level it is shown as under the Gaussian, below half of it as it is, in between in shares. on(acquire, along, wide) puts them in the place of processed; with none it is the package's own."""
import numpy as np
from scipy import ndimage as nd
KEEP = {}


def on(acquire, along=0.0, wide=(0.0, 0.0)):
    own = KEEP.setdefault("own", acquire.processed)
    if not along and not wide[0]: acquire.processed = own; return
    import dataclasses

    def processed(picture_v, display, processing, pitch_um, grey_v=None):
        p = np.asarray(picture_v, float)
        if wide[0] > 0:
            m = nd.gaussian_filter(p, wide[1] / pitch_um, mode="nearest"); w = np.clip(2 * m / wide[0] - 1, 0, 1); p = p + w * (m - p)
        a = display.row_offset_removal * processing
        if along > 0 and a > 0:
            o = nd.gaussian_filter1d(p, along / pitch_um, axis=1, mode="reflect"); p = np.maximum(p - a * (o - nd.gaussian_filter1d(o, 15, axis=0, mode="nearest")), 0.0); display = dataclasses.replace(display, row_offset_removal=0.0)
        return own(p, display, processing, pitch_um, grey_v)
    acquire.processed = processed
