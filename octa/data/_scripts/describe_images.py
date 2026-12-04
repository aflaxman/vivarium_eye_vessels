"""Describe every image file under the given directories: size, mode, dtype, value range.

usage: describe_images.py DIR [DIR ...] [--limit N]
Reads only; never executes anything from the data.
"""
import collections
import os
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = 400_000_000
EXTS = {".png", ".tif", ".tiff", ".bmp", ".jpg", ".jpeg", ".gif"}


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    limit = 0
    for a in sys.argv[1:]:
        if a.startswith("--limit="):
            limit = int(a.split("=")[1])
    for root in args:
        groups: dict[tuple, list[str]] = collections.defaultdict(list)
        n = 0
        for dirpath, _dirs, files in sorted(os.walk(root)):
            for name in sorted(files):
                if os.path.splitext(name)[1].lower() not in EXTS:
                    continue
                path = os.path.join(dirpath, name)
                try:
                    with Image.open(path) as im:
                        arr = np.asarray(im)
                        key = (
                            os.path.relpath(dirpath, root),
                            im.format,
                            im.mode,
                            im.size,
                            str(arr.dtype),
                            arr.shape,
                        )
                        info = (int(arr.min()), int(arr.max()), len(np.unique(arr)) if arr.size < 5e7 else -1)
                        dpi = im.info.get("dpi")
                except Exception as error:  # noqa: BLE001
                    key = (os.path.relpath(dirpath, root), "ERROR", str(error)[:80], 0, 0, 0)
                    info = (0, 0, 0)
                    dpi = None
                groups[key].append(f"{name} min={info[0]} max={info[1]} uniq={info[2]} dpi={dpi}")
                n += 1
        print(f"== {root}: {n} image files")
        for key, names in sorted(groups.items(), key=lambda kv: str(kv[0])):
            print(f"  dir={key[0]} format={key[1]} mode={key[2]} size(WxH)={key[3]} dtype={key[4]} shape={key[5]} n={len(names)}")
            shown = names if not limit else names[:limit]
            for entry in shown:
                print("     ", entry)
            if limit and len(names) > limit:
                print(f"      ... {len(names) - limit} more")


if __name__ == "__main__":
    main()
