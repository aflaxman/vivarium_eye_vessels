"""Census of the AROMA dataset: scans, fields, image kinds and pixel sizes.

usage: aroma_census.py UNPACKED_DIR
"""
import collections
import os
import re
import sys

import numpy as np
from PIL import Image


def main() -> None:
    root = sys.argv[1]
    kinds: dict[tuple, dict] = {}
    scans = collections.Counter()
    per_scan = collections.Counter()
    eyes = collections.Counter()
    folder_patterns = collections.Counter()
    field_by_scan = {}
    for split in ("AROMA_train", "AROMA_test"):
        base = os.path.join(root, split)
        for folder in sorted(os.listdir(base)):
            path = os.path.join(base, folder)
            if not os.path.isdir(path):
                continue
            folder_patterns[(split, re.sub(r"\d+", "#", folder))] += 1
            files = sorted(os.listdir(path))
            per_scan[(split, len(files))] += 1
            for name in files:
                m = re.search(r"Angio_20\((\d)mmx(\d)mm\)_(\d\d-\d\d-\d{4})_[\d-]+_(OD|OS)_sn\d+_+(.*?)__", name)
                if not m:
                    kinds.setdefault(("UNPARSED", name[:60]), {"n": 0})["n"] += 1
                    continue
                field = f"{m.group(1)}x{m.group(2)}"
                kind = m.group(5)
                field_by_scan[(split, folder)] = field
                eyes[(split, m.group(4))] += 1 if kind == "SuperficialAngioEnface" else 0
                key = (field, kind)
                entry = kinds.setdefault(key, {"n": 0, "sizes": collections.Counter(), "modes": collections.Counter(), "example": name})
                entry["n"] += 1
                if entry["n"] <= 40:
                    with Image.open(os.path.join(path, name)) as im:
                        arr = np.asarray(im)
                        grey = arr.ndim == 2 or bool((arr[..., 0] == arr[..., 1]).all() and (arr[..., 1] == arr[..., 2]).all())
                        entry["sizes"][im.size] += 1
                        entry["modes"][(im.mode, str(arr.dtype), "grey" if grey else "colour", int(arr.min()), int(arr.max()))] += 1
    for (split, folder), field in field_by_scan.items():
        scans[(split, field)] += 1
    print("scan folders by split and field:", dict(scans))
    print("files per scan folder:", dict(per_scan))
    print("eyes (superficial angio files):", dict(eyes))
    print("folder name patterns:", dict(folder_patterns))
    for key in sorted(kinds):
        entry = kinds[key]
        if key[0] == "UNPARSED":
            print("UNPARSED", key[1], entry["n"])
            continue
        print(f"{key[0]} | {key[1]:55s} n={entry['n']:4d} sizes={dict(entry['sizes'])} modes={dict(entry['modes'])}")


if __name__ == "__main__":
    main()
