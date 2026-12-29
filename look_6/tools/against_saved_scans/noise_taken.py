"""noise_taken.py : a trial rule of the removal on the static noise of a deep slab, laid over compose.noise_after_removal: with a = min(what the scan shows above / V, 1) and m its mean under a Gaussian of the sigma um, the noise N becomes max(N (1 + share a) (1 - k m) - V (level a + wide m), 0). on(P, level, share, wide, um, k)."""
import numpy as np
from scipy import ndimage as nd
KEEP = {}


def on(P, level=0.0, share=0.0, wide=0.0, um=60.0, k=0.0):
    KEEP.setdefault("own", P.compose.noise_after_removal)
    if level == share == wide == k == 0: P.compose.noise_after_removal = KEEP["own"]; return
    def taken(noise, above, _, unit):
        with np.errstate(under="ignore"):
            a = np.minimum(above / unit, 1.0); m = nd.gaussian_filter(a, um / (3000.0 / noise.shape[0]), mode="nearest")
            return np.maximum(noise * (1 + share * a) * np.maximum(1 - k * m, 0) - unit * (level * a + wide * m), 0.0)
    P.compose.noise_after_removal = taken
