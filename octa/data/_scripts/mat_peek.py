"""Peek at MATLAB .mat members of a zip archive without unpacking them fully.

usage: mat_peek.py ARCHIVE.zip
Prints the size of each member, the 128-byte MAT header text and, for HDF5-based v7.3 files, the
names of datasets found by scanning the first megabytes for the HDF5 signature.
"""
import struct
import sys
import zipfile


def main() -> None:
    with zipfile.ZipFile(sys.argv[1]) as archive:
        for info in archive.infolist():
            print(f"{info.filename}: {info.file_size} bytes unpacked, {info.compress_size} compressed, method {info.compress_type}")
            with archive.open(info) as handle:
                head = handle.read(4096)
            text = head[:116].decode("latin-1").strip()
            print("   header:", text)
            if b"\x89HDF\r\n\x1a\n" in head[:2048]:
                print("   format: MATLAB v7.3 (HDF5 container)")
            else:
                version, endian = struct.unpack("<H2s", head[124:128])
                print(f"   format: MAT v5 (version field {version:#x}, endian {endian!r})")
                dtype, nbytes = struct.unpack("<II", head[128:136])
                print(f"   first element: data type {dtype} ({'miCOMPRESSED' if dtype == 15 else 'miMATRIX' if dtype == 14 else 'other'}), {nbytes} bytes")


if __name__ == "__main__":
    main()
