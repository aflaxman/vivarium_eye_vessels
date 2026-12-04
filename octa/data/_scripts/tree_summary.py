"""Summarise a directory tree: per directory the number of files by extension and total size.

usage: tree_summary.py DIR [--depth=N] [--examples=N]
"""
import collections
import os
import sys


def main() -> None:
    root = sys.argv[1]
    depth = 99
    examples = 2
    for arg in sys.argv[2:]:
        if arg.startswith("--depth="):
            depth = int(arg.split("=")[1])
        if arg.startswith("--examples="):
            examples = int(arg.split("=")[1])
    total_files = 0
    total_bytes = 0
    agg: dict[str, dict] = {}
    for dirpath, _dirs, files in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        parts = [] if rel == "." else rel.split(os.sep)
        key = os.sep.join(parts[:depth]) if parts else "."
        entry = agg.setdefault(key, {"ext": collections.Counter(), "bytes": 0, "names": []})
        for name in files:
            ext = os.path.splitext(name)[1].lower() or "(none)"
            entry["ext"][ext] += 1
            size = os.path.getsize(os.path.join(dirpath, name))
            entry["bytes"] += size
            total_files += 1
            total_bytes += size
            if len(entry["names"]) < examples:
                entry["names"].append(os.path.join(os.sep.join(parts[depth:]), name) if len(parts) > depth else name)
    for key in sorted(agg):
        entry = agg[key]
        if not entry["ext"]:
            continue
        exts = ", ".join(f"{n} {e}" for e, n in sorted(entry["ext"].items()))
        print(f"{key}/  [{exts}; {entry['bytes'] / 1e6:.1f} MB]  e.g. {entry['names']}")
    print(f"TOTAL {total_files} files, {total_bytes / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
