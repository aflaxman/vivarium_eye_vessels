"""Summarise a zip archive without unpacking: files and bytes per directory (to a depth), suspicious paths.

usage: zip_summary.py ARCHIVE.zip [--depth=N]
"""
import collections
import os
import sys
import zipfile


def main() -> None:
    path = sys.argv[1]
    depth = 3
    for arg in sys.argv[2:]:
        if arg.startswith("--depth="):
            depth = int(arg.split("=")[1])
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
    agg: dict[str, list] = collections.OrderedDict()
    bad = []
    total = 0
    for info in infos:
        name = info.filename
        if name.startswith("/") or ".." in name.split("/"):
            bad.append(name)
        if info.is_dir():
            continue
        parts = name.split("/")
        key = "/".join(parts[:-1][:depth])
        ext = os.path.splitext(parts[-1])[1].lower() or "(none)"
        entry = agg.setdefault(key, [collections.Counter(), 0, parts[-1]])
        entry[0][ext] += 1
        entry[1] += info.file_size
        total += info.file_size
    print(f"{os.path.basename(path)}: {sum(sum(e[0].values()) for e in agg.values())} files, {total / 1e6:.1f} MB unpacked, suspicious paths: {len(bad)} {bad[:3]}")
    for key, (exts, size, example) in agg.items():
        ext_text = ", ".join(f"{n} {e}" for e, n in sorted(exts.items()))
        print(f"  {key}/  [{ext_text}; {size / 1e6:.1f} MB] e.g. {example}")


if __name__ == "__main__":
    main()
