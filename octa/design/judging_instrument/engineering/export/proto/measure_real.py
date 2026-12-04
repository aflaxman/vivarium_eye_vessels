"""The matched measurements on the real images of every device, pattern and slab.

    python -I measure_real.py OUT.json [PART]    PART: 0 or 1 of two halves (two processes), default all

Per image: grey levels, background in the avascular zone, grain, spectrum, lines; cross-sections for
up to WIDTH_LIMIT images per group. Per pair of slabs of one scan: replica of the large superficial
vessels. The output keeps one record per image (path left out for restricted data).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import analysis as an
import realdata as rd

WIDTH_LIMIT = 40
GROUP_LIMIT = 150


def has_icon(entry: rd.Real) -> bool:
    return entry.dataset in ("ut_fsocta", "edmond", "rose1")


def pixel_um(entry: rd.Real, shape: tuple[int, int]) -> float:
    return entry.um if entry.um else 1000.0 * entry.field / shape[1]


def main() -> None:
    out_path = Path(sys.argv[1])
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    entries = rd.everything()
    groups: dict[tuple, list[rd.Real]] = {}
    for e in entries:
        groups.setdefault((e.device, e.field, e.slab, e.dataset), []).append(e)
    rng = np.random.default_rng(7)
    records = []
    started = time.time()
    for g_index, (group, members) in enumerate(sorted(groups.items())):
        if part is not None and g_index % 2 != part:
            continue
        order = rng.permutation(len(members))
        chosen = [members[i] for i in order[:GROUP_LIMIT]]
        for rank, e in enumerate(chosen):
            img = rd.read(e)
            um = pixel_um(e, img.shape)
            valid = an.icon_mask(img.shape, e.device, has_icon(e))
            small = e.dataset == "giarratano"
            record = {
                "device": e.device,
                "field": e.field,
                "slab": e.slab,
                "dataset": e.dataset,
                "key": e.key,
                "note": e.note,
                "um": um,
                "pixels": img.shape[0],
            }
            if small:
                record["grey"] = an.grey_levels(img, valid)
                record["spectrum"] = an.radial_spectrum(img, valid)
                sections = an.cross_sections(img, um, valid, limit=600, reach_um=60.0)
                record["widths"] = an.width_summary(sections, float(np.percentile(img, 99.5)))
            else:
                record.update(an.everything(img, um, valid, widths=rank < WIDTH_LIMIT and e.dataset != "coips"))
                record["hist"] = [round(float(v), 6) for v in an.histogram(img, valid)]
                zone = an.avascular_zone(img, um, valid)
                if zone["ok"]:
                    record["zone_hist"] = [round(float(v), 6) for v in an.histogram(img, zone["inner"])]
                vessels = an.large_vessels(img, valid)
                core = an.ndi.binary_erosion(vessels["core"], structure=np.ones((3, 3), dtype=bool))
                if core.sum() >= 150:
                    record["core_hist"] = [round(float(v), 6) for v in an.histogram(img, core)]
            records.append(record)
        print(group, len(chosen), f"{time.time() - started:.0f} s", flush=True)

    # pairs of slabs of one scan
    pairs = []
    by_scan: dict[tuple, dict[str, rd.Real]] = {}
    for e in entries:
        by_scan.setdefault((e.dataset, e.device, e.field, e.key), {})[e.slab] = e
    for index, ((dataset, device, field, key), slabs) in enumerate(sorted(by_scan.items())):
        if part is not None and index % 2 != part:
            continue
        if "superficial" not in slabs:
            continue
        sup = rd.read(slabs["superficial"])
        um = pixel_um(slabs["superficial"], sup.shape)
        valid = an.icon_mask(sup.shape, device, has_icon(slabs["superficial"]))
        for other in ("deep", "deep_pr", "retina", "all"):
            if other in slabs:
                deep = rd.read(slabs[other])
                if deep.shape != sup.shape:
                    continue
                result = an.replica(deep, sup, um, valid)
                result.update({"dataset": dataset, "device": device, "field": field, "key": key, "slab": other})
                pairs.append(result)
    out_path.write_text(json.dumps({"images": records, "pairs": pairs}, default=float))
    print("wrote", out_path, len(records), "images", len(pairs), "pairs", f"{time.time() - started:.0f} s")


if __name__ == "__main__":
    main()
