"""Real pictures of each device through instrument_stats.scan_statistics: statistics of each set, numbers only.

    python -I real_reference.py [DEVICE ...]        -> out/real_reference.json (a device that is there is skipped)

Development parts only:
  angiovue_3mm      ROSE-1, the 30 scans of the training folders (restricted: numbers only, no picture is written)
  angiovue_regions  Giarratano's regions 1 to 30 with their tracings (stroke of a tracing: area over length)
  triton_3mm        OCTAGON, healthy, 3 mm: 36 eyes (in no test)
  plex_3mm          AROMA, 3 mm, graded Good: 109 scans (in no test)
The file holds, per device, slab and statistic, the median, quartiles, range and count over the pictures:
never one entry per picture.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument_stats as st  # noqa: E402
from instrument_stats import ms, rd  # noqa: E402
from skimage.morphology import skeletonize  # noqa: E402

OUT = HERE / "out" / "real_reference.json"
SPLITS = json.loads((st.OCTA / "eval" / "splits.json").read_text())["splits"]
DEVELOPMENT_REGIONS = set(SPLITS["giarratano"]["train"]) | set(SPLITS["giarratano"]["val"])


def items(device: str) -> list[dict]:
    if device == "angiovue_3mm":
        found = [i for i in rd.scans(device) if i["key"].startswith("train_")]
        assert len(found) == 30 and not any("test" in str(p) for i in found for p in i["slabs"].values())
        return found
    if device == "angiovue_regions":
        found = [i for i in rd.scans(device) if i["key"] in DEVELOPMENT_REGIONS]
        assert len(found) == 30 and max(int(i["key"]) for i in found) == 30
        return found
    if device == "plex_3mm":
        return [i for i in rd.scans(device, quality=("Good",))]
    return rd.scans(device)


def measure(device: str) -> dict:
    rows: dict[str, list[dict]] = {}
    start = time.time()
    found = items(device)
    for n, item in enumerate(found):
        if device == "angiovue_regions":
            img = rd.read_grey(item["slabs"]["superficial"])
            result = st._flat(ms.measure_picture(img, item["um"], None, region_only=True))
            label = np.asarray(Image.open(item["label"]).convert("L")) > 0
            length = ms.skeleton_length_px(skeletonize(label))
            result.update({"label_fraction": float(label.mean()), "label_stroke_px": float(label.sum() / length), "label_mm_per_mm2": float(length * item["um"] * 1e-3 / (label.size * item["um"] ** 2 * 1e-6)), "grey_on_label": float(img[label].mean()), "grey_off_label": float(img[~label].mean())})
            results = {"superficial": result}
        else:
            pictures = {slab: rd.read_grey(path) for slab, path in item["slabs"].items() if slab in ("superficial", "deep", "all")}
            results = st.scan_statistics(pictures, item["um"], device)
        for slab, result in results.items():
            rows.setdefault(slab, []).append(result)
        if n % 10 == 0:
            print(f"{device}: {n + 1} of {len(found)}, {time.time() - start:.0f} s", flush=True)
    out = {"pictures": len(found), "um": found[0]["um"], "seconds": round(time.time() - start, 1), "slabs": {}}
    for slab, entries in rows.items():
        keys = sorted({k for e in entries for k, v in e.items() if isinstance(v, (int, float)) and not isinstance(v, bool)})
        out["slabs"][slab] = {k: st.summary([e.get(k) for e in entries]) for k in keys}
        out["slabs"][slab]["zone_found"] = {"n": len(entries), "share": float(np.mean([bool(e.get("zone_ok", False)) for e in entries]))}
    return out


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    for device in sys.argv[1:] or ("angiovue_regions", "triton_3mm", "angiovue_3mm", "plex_3mm"):
        if device in done:
            continue
        done[device] = measure(device)
        OUT.write_text(json.dumps(done, indent=1, default=float) + "\n")
        print(f"{device}: done, {done[device]['pictures']} pictures, {done[device]['seconds']} s", flush=True)


if __name__ == "__main__":
    main()
