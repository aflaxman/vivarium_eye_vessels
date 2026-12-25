"""Both pictures of a network from one scan as the package is to make them: the slab under the removal of projections has a local background of its own ('own' = share, sigma um) and may keep a haze ('haze' = level V, sigma um, power): the vessels above, held at V and blurred, added as the background is taken, before the cut at 0; 'patch' = spread of the share of the background that is taken from place to place, share of a random blur, sigma of the patches in um, sigma of the blur in um; 'lower' a level in V that is taken off everywhere. pictures2(net, settings, seed, slabs). Settings by their places in a preset; 'own.0', 'own.1', 'haze.0', 'haze.1' are the new ones."""
import dataclasses
import numpy as np
from scipy import ndimage
from whole_camera import camera_of, scene_of, acquire, Acquisition
from vivarium_eye_vessels.octa import compose
_processed, _grey, _lost = acquire.processed, compose.grey_of_removal, compose.lost_to_removal
HALO_AT = 0.3  # V
def pictures3(net, settings, seed, slabs=("superficial", "deep")):
    s = dict(settings); own = (s.pop("own.0", 0.), s.pop("own.1", 0.)); haze = (s.pop("haze.0", 0.), s.pop("haze.1", 60.), s.pop("haze.2", 1.)); lower = s.pop("lower", 0.); veil = s.pop("veil", 0.); grain = s.pop("haze.3", 0.); halo = (s.pop("halo.0", 0.), s.pop("halo.1", 40.), s.pop("halo.2", 1.)); patch = (s.pop("patch.0", 0.), s.pop("patch.1", 0.), s.pop("patch.2", 50.), s.pop("patch.3", 18.)); cam = camera_of(s); seen = {}; order = list(slabs); calls = []
    def grey(above, level, unit, power=1.0, sigma_px=0.0):
        seen["above"] = np.minimum(np.asarray(above, float) / unit, 1.0); return _grey(above, level, unit, power, sigma_px)
    def lost(above, loss, unit, power=1.0):
        out = _lost(above, loss, unit, power)
        if veil > 0: out = 1 - (1 - out) * (1 - np.clip(veil * ndimage.gaussian_filter(np.minimum(np.asarray(above, float) / unit, 1.0) ** haze[2], haze[1] / 10.0, mode="nearest"), 0.0, 0.9))
        return out
    def processed(picture, display, processing, pitch, veil_v=None):
        n = len(calls); calls.append(1)
        if n < len(order) and order[n] == "deep":
            q = np.asarray(picture, float); share, sigma = own; most = display.background_most; around = ndimage.gaussian_filter(np.minimum(q, most) if most > 0 else q, sigma / pitch, mode="nearest"); q = q - share * around
            if halo[0] > 0: q = q + halo[0] * ndimage.gaussian_filter((np.asarray(picture, float) / HALO_AT) ** halo[2], halo[1] / pitch, mode="nearest")
            if haze[0] > 0: v = haze[0] * ndimage.gaussian_filter(seen["above"] ** haze[2], haze[1] / pitch, mode="nearest"); g = np.random.default_rng([int(seed), 78]).normal(size=q.shape); g = ndimage.gaussian_filter(g, 0.75); g = g / g.std(); q = q + v * np.maximum(1 + grain * g, 0.0)
            if patch[0] > 0 or patch[1] > 0:
                g = np.random.default_rng([int(seed), 77]); w = ndimage.gaussian_filter(g.normal(size=q.shape), patch[2] / pitch, mode="wrap"); w = w / w.std()
                if patch[0] > 0: q = q + patch[0] * w * around
                if patch[1] > 0: k = np.clip(patch[1] * (0.5 + 0.5 * w), 0.0, 1.0); soft = ndimage.gaussian_filter(np.asarray(picture, float), patch[3] / pitch, mode="nearest"); q = (1 - k) * q + k * (soft - share * around)
            return np.maximum(q - lower, 0.0)
        return _processed(picture, display, processing, pitch, veil_v)
    acquire.processed, compose.grey_of_removal, compose.lost_to_removal = processed, grey, lost
    try: p = acquire.acquire(scene_of(net, cam), seed, Acquisition(), slabs=slabs)
    finally: acquire.processed, compose.grey_of_removal, compose.lost_to_removal = _processed, _grey, _lost
    return p.images
