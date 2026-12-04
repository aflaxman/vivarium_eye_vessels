"""Spread of the picture statistics of tools/spread_stats.py between real pictures of one device
(3 mm, superficial slab). Run with python -I: the data folders are untrusted input.

    python -I -B real_spread.py OUT.json

AngioVue: ROSE-1 superficial (39 pictures; restricted: numbers only). Triton: OCTAGON, healthy
(36). PLEX Elite: AROMA 3 mm superficial (137), all grades and the scans graded Good alone when
the table of grades can be read.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import spread_stats as ss  # noqa: E402

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
DATA, RESTRICTED = OCTA / "data", OCTA / "restricted"


def read(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        if im.mode in ("RGBA", "LA"):
            im = im.convert("RGB")
        return np.asarray(im.convert("L"), dtype=np.float32)


def main() -> None:
    out = {}
    rows, sizes = [], set()
    for part in ("train", "test"):
        for path in sorted((RESTRICTED / "rose/unpacked/ROSE/ROSE-1/SVC" / part / "img").glob("*.tif")):
            a = read(path)
            sizes.add(a.shape)
            rows.append(ss.picture_statistics(a, 3000.0 / a.shape[0]))
    out["angiovue_3mm (ROSE-1 superficial, restricted)"] = {"sizes": sorted(map(list, sizes)), **ss.spread(rows)}
    rows, sizes = [], set()
    for path in sorted((DATA / "octagon/unpacked/OCTAGON2.0/health_labeled").rglob("angio3superf.tif")):
        a = read(path)
        sizes.add(a.shape)
        rows.append(ss.picture_statistics(a, 3000.0 / a.shape[0]))
    out["triton_3mm (OCTAGON healthy)"] = {"sizes": sorted(map(list, sizes)), **ss.spread(rows)}
    rows, sizes = [], set()
    for part in ("AROMA_train", "AROMA_test"):
        for folder in sorted((DATA / "aroma/unpacked" / part).iterdir()):
            if not folder.is_dir():
                continue
            for path in sorted(folder.glob("*.png")):
                if re.search(r"_sn\d+_SuperficialAngioEnface__", path.name) and "(3mmx3mm)" in path.name:
                    a = read(path)
                    sizes.add(a.shape)
                    rows.append(ss.picture_statistics(a, 3000.0 / a.shape[0]))
    out["plex_3mm (AROMA, all grades)"] = {"sizes": sorted(map(list, sizes)), **ss.spread(rows)}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    for name, s in out.items():
        print(name, "n", s["n"], "sizes", s["sizes"])
        for k, v in s.items():
            if isinstance(v, dict):
                print(f"   {k}: median {v['median']:.3f} quartiles {v['q1']:.3f} to {v['q3']:.3f} sd {v['sd']:.3f}")


if __name__ == "__main__":
    main()
