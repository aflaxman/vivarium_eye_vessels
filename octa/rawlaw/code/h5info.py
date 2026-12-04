"""Structure of the two MATLAB 7.3 (HDF5) files: datasets, shapes, types, chunks, compression. Reads no data
but one small block to time the reading.
    python -I h5info.py TOMRAW TOMDARK
"""
import sys, time
import h5py
import numpy as np

for path in sys.argv[1:]:
    with h5py.File(path, "r") as f:
        print(path)
        def show(name, obj):
            if isinstance(obj, h5py.Dataset):
                print("  ", name, obj.shape, obj.dtype, "chunks", obj.chunks, "compression", obj.compression, obj.compression_opts, dict(obj.attrs))
        f.visititems(show)
        for name in f:
            d = f[name]
            if isinstance(d, h5py.Dataset) and d.ndim == 4:
                t = time.time()
                block = d[:, 0:4, :, :] if d.shape[1] >= 4 else d[...]
                print("   first block", block.shape, block.dtype, "read in %.2f s" % (time.time() - t))
                c = block["real"] + 1j * block["imag"]
                print("   abs: mean %.4g, max %.4g; finite %s" % (np.abs(c).mean(), np.abs(c).max(), np.isfinite(c).all()))
