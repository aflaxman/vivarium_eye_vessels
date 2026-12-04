"""A reader of one compound (real, imag) dataset of a MATLAB v7.3 file through the HDF5 library that PyTables
brings along (ctypes; h5py is not installed and PyTables does not read compound arrays). Read only.

    with Complex4D(path, "tomRaw") as d:   d.shape;  d.read(channel, b0, b1) -> complex64 (b1 - b0, a-lines, depth)
"""
from __future__ import annotations

import ctypes
import glob
import os

import numpy as np

_HID = ctypes.c_int64
_U64P = ctypes.POINTER(ctypes.c_uint64)


def _lib():
    import tables

    folder = os.path.join(os.path.dirname(os.path.dirname(tables.__file__)), "tables.libs")
    path = glob.glob(os.path.join(folder, "libhdf5-*.so*"))[0]
    lib = ctypes.CDLL(path)
    lib.H5open.restype = ctypes.c_int
    lib.H5Fopen.restype, lib.H5Fopen.argtypes = _HID, [ctypes.c_char_p, ctypes.c_uint, _HID]
    lib.H5Dopen2.restype, lib.H5Dopen2.argtypes = _HID, [_HID, ctypes.c_char_p, _HID]
    lib.H5Dget_space.restype, lib.H5Dget_space.argtypes = _HID, [_HID]
    lib.H5Sget_simple_extent_ndims.restype, lib.H5Sget_simple_extent_ndims.argtypes = ctypes.c_int, [_HID]
    lib.H5Sget_simple_extent_dims.restype, lib.H5Sget_simple_extent_dims.argtypes = ctypes.c_int, [_HID, _U64P, _U64P]
    lib.H5Sselect_hyperslab.restype, lib.H5Sselect_hyperslab.argtypes = ctypes.c_int, [_HID, ctypes.c_int, _U64P, _U64P, _U64P, _U64P]
    lib.H5Screate_simple.restype, lib.H5Screate_simple.argtypes = _HID, [ctypes.c_int, _U64P, _U64P]
    lib.H5Tcreate.restype, lib.H5Tcreate.argtypes = _HID, [ctypes.c_int, ctypes.c_size_t]
    lib.H5Tinsert.restype, lib.H5Tinsert.argtypes = ctypes.c_int, [_HID, ctypes.c_char_p, ctypes.c_size_t, _HID]
    lib.H5Dread.restype, lib.H5Dread.argtypes = ctypes.c_int, [_HID, _HID, _HID, _HID, _HID, ctypes.c_void_p]
    for name in ("H5Dclose", "H5Fclose", "H5Sclose", "H5Tclose"):
        getattr(lib, name).restype, getattr(lib, name).argtypes = ctypes.c_int, [_HID]
    assert lib.H5open() >= 0
    return lib


class Complex4D:
    def __init__(self, path: str, name: str):
        self.lib = _lib()
        self.file = self.lib.H5Fopen(path.encode(), 0, 0)
        assert self.file >= 0, "cannot open the file"
        self.dset = self.lib.H5Dopen2(self.file, name.encode(), 0)
        assert self.dset >= 0, "no such dataset"
        space = self.lib.H5Dget_space(self.dset)
        rank = self.lib.H5Sget_simple_extent_ndims(space)
        dims = (ctypes.c_uint64 * rank)()
        self.lib.H5Sget_simple_extent_dims(space, dims, None)
        self.shape = tuple(int(d) for d in dims)
        self.lib.H5Sclose(space)
        native_float = _HID.in_dll(self.lib, "H5T_NATIVE_FLOAT_g").value
        self.memtype = self.lib.H5Tcreate(6, 8)  # H5T_COMPOUND
        assert self.lib.H5Tinsert(self.memtype, b"real", 0, native_float) >= 0
        assert self.lib.H5Tinsert(self.memtype, b"imag", 4, native_float) >= 0

    def read(self, channel: int, b0: int, b1: int) -> np.ndarray:
        rank = len(self.shape)
        start = (ctypes.c_uint64 * rank)(channel, b0, 0, 0)
        count = (ctypes.c_uint64 * rank)(1, b1 - b0, self.shape[2], self.shape[3])
        space = self.lib.H5Dget_space(self.dset)
        assert self.lib.H5Sselect_hyperslab(space, 0, start, None, count, None) >= 0
        mem = self.lib.H5Screate_simple(rank, count, None)
        out = np.empty((b1 - b0, self.shape[2], self.shape[3]), dtype=np.complex64)
        assert self.lib.H5Dread(self.dset, self.memtype, mem, space, 0, out.ctypes.data_as(ctypes.c_void_p)) >= 0, "read failed"
        self.lib.H5Sclose(mem)
        self.lib.H5Sclose(space)
        return out

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.lib.H5Tclose(self.memtype)
        self.lib.H5Dclose(self.dset)
        self.lib.H5Fclose(self.file)
