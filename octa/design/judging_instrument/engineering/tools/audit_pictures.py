"""Do pictures that the two designers left outside the restricted folder show ROSE-1 images?

    python -I -B audit_pictures.py OUT.json

Looks, in every PNG under design/physics and design/export (sheets and working pictures), for the
central 96 x 96 pixels of each of the 39 ROSE-1 superficial images, at the picture's own scale and
at half and a third of it (sheets often enlarge tiles), by normalised cross-correlation. A copy of
a real image gives a peak near 1; unrelated pictures stay below about 0.4. Only correlation values
are written; nothing of an image is stored.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from skimage.feature import match_template

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
ROSE = OCTA / "restricted/rose/unpacked/ROSE/ROSE-1/SVC"


def grey(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGB")
        return np.asarray(im.convert("L"), dtype=np.float32)


def main() -> None:
    templates = []
    for part in ("train", "test"):
        for path in sorted((ROSE / part / "img").glob("*.tif")):
            a = grey(path)
            templates.append(a[104:200, 104:200])
    candidates = []
    for design in ("physics", "export"):
        candidates += sorted((OCTA / "design" / design).rglob("*.png"))
    only = sys.argv[2:] or None
    out = {}
    for path in candidates:
        name = str(path.relative_to(OCTA / "design"))
        if only and not any(key in name for key in only):
            continue
        picture = grey(path)
        best = 0.0
        for scale in (1.0, 0.5, 1.0 / 3.0):
            if scale != 1.0:
                size = (max(1, int(picture.shape[1] * scale)), max(1, int(picture.shape[0] * scale)))
                scaled = np.asarray(Image.fromarray(picture).resize(size, Image.BILINEAR))
            else:
                scaled = picture
            if min(scaled.shape) < 96:
                continue
            for template in templates:
                best = max(best, float(match_template(scaled, template).max()))
        out[name] = best
        print(f"{best:.2f}  {name}", flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    hits = {k: v for k, v in out.items() if v > 0.8}
    print("pictures with a peak above 0.8:", hits or "none")


if __name__ == "__main__":
    main()
