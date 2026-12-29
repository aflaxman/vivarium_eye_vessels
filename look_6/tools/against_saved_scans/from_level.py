"""from_level.py : a trial rule of the display: the local background is the mean of what lies ABOVE a level of V (held at background_most), so that plain noise takes nothing of itself away. on(level) lays it over acquire.processed."""
import numpy as np
from scipy import ndimage
KEEP = {}


def on(level):
    import pack_render as P
    KEEP.setdefault("own", P.acquire.processed)
    if not level: P.acquire.processed = KEEP["own"]; return
    A = P.acquire

    def processed(picture_v, display, processing, pitch_um, grey_v=None):
        picture = np.asarray(picture_v, dtype=np.float64); of_rows = display.row_offset_removal * processing
        if of_rows > 0:
            rows = picture.mean(axis=1, keepdims=True)
            if display.row_offset_over_um > 0: rows = ndimage.gaussian_filter1d(picture, display.row_offset_over_um / pitch_um, axis=1, mode="reflect")
            trend = ndimage.gaussian_filter1d(rows, A._ROW_TREND_ROWS, axis=0, mode="nearest"); picture = np.maximum(picture - of_rows * (rows - trend), 0.0)
        share, sigma = display.local_background; held = np.minimum(picture, display.background_most) if display.background_most > 0 else picture
        with np.errstate(under="ignore"): around = ndimage.gaussian_filter(np.maximum(held - level, 0.0), sigma / pitch_um, mode="nearest")
        picture = picture - share * processing * around
        if display.background_wide[0] > 0: picture = picture - display.background_wide[0] * processing * ndimage.gaussian_filter(np.maximum(held - level, 0.0), display.background_wide[1] / pitch_um, mode="nearest")
        if grey_v is not None: picture = picture + grey_v
        return np.maximum(picture, 0.0)
    P.acquire.processed = processed
