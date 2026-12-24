"""A slab whose top is not a step: a depth cell counts by the share of a normal distribution of so many um about the top that lies above its middle. A trial for the deep slab."""
import dataclasses
import numpy as np
from scipy.special import ndtr
from vivarium_eye_vessels.octa import raster, scene as sc


@dataclasses.dataclass(frozen=True, eq=False)
class SoftSlab(sc.Slab):
    soft_um: float = 0.0

    def _far(self, k):
        return raster.DZ_UM * k + raster.DZ_UM / 2.0 - self.top_um

    def holds(self, k):
        return (self._far(k) > -2.3 * self.soft_um) & (k < self.end)

    def left_by_fade(self, k, fade):
        return ndtr(self._far(k) / self.soft_um)


def softened(one, um, name="deep"):
    """The scene ``one`` with a soft top of its slab ``name`` (its preset has to have a fade above 0 there, which is not read)."""
    s = one.slabs[name]; new = dict(one.slabs); new[name] = SoftSlab(**{f.name: getattr(s, f.name) for f in dataclasses.fields(sc.Slab)}, soft_um=um); object.__setattr__(one, "slabs", new); return one
