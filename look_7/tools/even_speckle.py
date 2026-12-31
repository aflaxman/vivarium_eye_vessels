"""even_speckle.py : a rule of the speckle on trial, laid over the package's project(): where the signal without speckle, c (1 for a beam that sees nothing but free flow), is above c0, a place keeps the share (1 - c) / (1 - c0) of its own speckle, 'least' at the least, and has for the rest that of its neighbourhood: the flow with speckle over the flow without, both under a Gaussian of 'over' A-scans. So a wide vessel keeps its brightness and its profile and loses its grain. on(acquire, c0, over, least); c0 0 is the package's own."""
import numpy as np
from scipy import ndimage as nd
KEEP = {}


def on(acquire, c0=0.0, over=1.5, least=0.0):
    own = KEEP.setdefault("own", acquire.project)
    if not c0: acquire.project = own; return

    def project(*a, **k):
        r = own(*a, **k)
        for name in r.flow:
            flow, clean = r.flow[name], r.clean[name]
            with np.errstate(under="ignore"):
                w = np.clip((1 - clean) / (1 - c0), least, 1.0); c = nd.gaussian_filter(clean, over, mode="nearest"); f = nd.gaussian_filter(flow, over, mode="nearest"); of = np.divide(f, c, out=np.ones_like(f), where=c > 1e-6)
                r.flow[name] = np.where(clean > 0, w * flow + (1 - w) * clean * of, flow)
        return r
    acquire.project = project
