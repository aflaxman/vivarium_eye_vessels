"""network.to_volume on the eye of seed 2001: time, peak resident memory, slices with lumen.
python chk_volume.py NX NY NZ HALF_XY_MM HALF_Z_MM"""
import sys, time, resource, json
import numpy as np
import chk_lib as L
from vivarium_eye_vessels.retina import network
nx, ny, nz = (int(v) for v in sys.argv[1:4]); hxy, hz = float(sys.argv[4]), float(sys.argv[5])
state, nodes = L.grow(2001)
extent = ((-hxy, hxy), (-hxy, hxy), (-hz, hz))
t0 = time.perf_counter()
v = network.to_volume(nodes, (nx, ny, nz), extent)
dt = time.perf_counter() - t0
voxel = (2 * hxy / nx) * (2 * hxy / ny) * (2 * hz / nz)
out = dict(shape=[nx, ny, nz], voxel_um=[2000 * hxy / nx, 2000 * hxy / ny, 2000 * hz / nz], seconds=round(dt, 2), rss_peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), array_mb=round(v.nbytes / 1e6), slices_with_lumen=int((v.sum(axis=(0, 1, 2)) > 0).sum()), lumen_mm3=[float(v[0].sum() * voxel), float(v[1].sum() * voxel)], dtype=str(v.dtype), max=float(v.max()))
if nz == 1:
    # en face: array times depth = lumen path length under each pixel (mm); compare with length x area of the vessels in the block
    net = L.Net(nodes)
    clipped = L.clipped_length(net.p0, net.p1, (0.0, 0.0, hxy))
    out["lumen_mm3_from_segments"] = float((clipped * np.pi * net.radius[net.seg_node] ** 2).sum())
print(json.dumps(out))
