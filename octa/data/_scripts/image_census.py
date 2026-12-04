"""Census of image files: groups by (format, mode, size, dtype) and by a file-name pattern.

usage: image_census.py DIR [--by=pattern|dir] [--maxfiles=N]
Prints one line per group with count, value range and an example.
"""
import collections
import os
import re
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = 600_000_000
EXTS = {".png", ".tif", ".tiff", ".bmp", ".jpg", ".jpeg", ".gif"}


def pattern(name: str) -> str:
    return re.sub(r"\d+", "#", name)


def main() -> None:
    root = sys.argv[1]
    by = "pattern"
    maxfiles = 0
    for arg in sys.argv[2:]:
        if arg.startswith("--by="):
            by = arg.split("=")[1]
        if arg.startswith("--maxfiles="):
            maxfiles = int(arg.split("=")[1])
    groups: dict[tuple, dict] = collections.OrderedDict()
    count = 0
    for dirpath, _dirs, files in sorted(os.walk(root)):
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() not in EXTS:
                continue
            path = os.path.join(dirpath, name)
            count += 1
            if maxfiles and count > maxfiles:
                break
            try:
                with Image.open(path) as im:
                    n_frames = getattr(im, "n_frames", 1)
                    arr = np.asarray(im)
                    fmt, mode, size = im.format, im.mode, im.size
                    dpi = im.info.get("dpi")
                lo, hi = int(arr.min()), int(arr.max())
                uniq = int(len(np.unique(arr))) if arr.size <= 30_000_000 else -1
                gray = bool(arr.ndim == 2 or (arr[..., 0] == arr[..., 1]).all() and (arr[..., 1] == arr[..., 2]).all())
                dtype = str(arr.dtype)
            except Exception as error:  # noqa: BLE001
                fmt, mode, size, dtype, lo, hi, uniq, gray, n_frames, dpi = "ERROR", str(error)[:60], (0, 0), "", 0, 0, 0, False, 0, None
            rel_dir = os.path.relpath(dirpath, root)
            label = pattern(name) if by == "pattern" else rel_dir
            key = (label, fmt, mode, size, dtype, n_frames)
            g = groups.setdefault(key, {"n": 0, "lo": lo, "hi": hi, "uniq": [], "gray": True, "ex": os.path.join(rel_dir, name), "dpi": dpi})
            g["n"] += 1
            g["lo"] = min(g["lo"], lo)
            g["hi"] = max(g["hi"], hi)
            g["uniq"].append(uniq)
            g["gray"] = g["gray"] and gray
    print(f"{root}: {count} image files, {len(groups)} groups")
    for key, g in groups.items():
        uniq = g["uniq"]
        print(
            f"  n={g['n']:5d} {key[1]} mode={key[2]} WxH={key[3][0]}x{key[3][1]} {key[4]} frames={key[5]} "
            f"range=[{g['lo']},{g['hi']}] unique values median={int(np.median(uniq))} max={max(uniq)} "
            f"grey={'yes' if g['gray'] else 'no'} dpi={g['dpi']} | {key[0]} | e.g. {g['ex']}"
        )


if __name__ == "__main__":
    main()
