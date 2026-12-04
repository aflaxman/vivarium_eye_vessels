"""AngioVue: the amount of capillaries in regions of 91 x 91 pixels, real against rendered, by one measure.

    python -I angiovue_regions.py            -> out/angiovue_regions.json

The two real AngioVue sets do not agree on how full a superficial picture is, so the renders are set beside
both. Five regions per picture, as the set of Giarratano et al. has them and as the measuring judge cut them
(measure_run.region_tiles: one on the zone and four that share a row or a column of pixels with it), each
through measures.measure_picture(region_only=True):
  real      Giarratano's regions 1 to 30 (development part);
            regions cut the same way from the 30 ROSE-1 training scans (restricted: numbers only);
  rendered  round 1 "units", the four calibration eyes, noise seeds 1 and 2, both forms.
For each set the statistics over all its regions (the foveal and the four others together), and for the cut
sets also over the four regions beside the zone alone.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument_stats as st  # noqa: E402
import octa_render as R  # noqa: E402
from instrument_stats import ms, rd  # noqa: E402

sys.path.insert(0, str(st.MEASURE_CODE))
import measure_run as mr  # noqa: E402

KEYS = ("skeleton_mm_per_mm2", "density", "grey_p50", "grey_black_share", "ridge_gap_rel", "ridge_brightness_rel", "ridge_beading_cv", "V")
EYES = (9001, 9002, 9003, 9004)
SEEDS = (1, 2)


def regions(img: np.ndarray, um: float, device: str) -> dict:
    """name -> measurements of the five regions of a full picture, about the centre of its zone."""
    img = img.astype(np.float32)
    valid = rd.valid_mask(device, img.shape)
    wide = ms.wide_vessels(img, um, valid)
    v = wide["V"] if wide is not None else float(np.percentile(img[valid], 99.5))
    zone = ms.avascular_zone(ms.vessel_mask(img, valid, v), um, valid)
    return {name: st._flat(ms.measure_picture(tile, um, None, region_only=True)) for name, tile in mr.region_tiles(img, zone["row"], zone["col"]).items()}


def table(rows: list[dict]) -> dict:
    return {key: st.summary([row.get(key) for row in rows]) for key in KEYS}


def main() -> None:
    out: dict = {}
    um = rd.UM["angiovue_3mm"]
    found = [i for i in rd.scans("angiovue_regions") if int(i["key"]) <= 30]
    out["real: Giarratano regions 1 to 30"] = {"all regions": table([st._flat(ms.measure_picture(rd.read_grey(i["slabs"]["superficial"]), i["um"], None, region_only=True)) for i in found])}
    rose = [i for i in rd.scans("angiovue_3mm") if i["key"].startswith("train_")]
    assert len(rose) == 30
    cut = [regions(rd.read_grey(i["slabs"]["superficial"]), um, "angiovue_3mm") for i in rose]
    out["real: ROSE-1 training scans, regions cut the same way"] = {"all regions": table([r for c in cut for r in c.values()]), "beside the zone": table([r for c in cut for n, r in c.items() if n != "fovea"])}
    print("real sets measured", flush=True)
    dev = R.device("angiovue_3mm")
    rendered: dict = {"all": [], "loss": []}
    for eye in EYES:
        scene = R.build_scene(R.load_network(HERE / "units_ref" / "networks" / f"{eye}_fovea3mm"), dev, label_layers=False)
        for seed in SEEDS:
            for form in rendered:
                rendered[form].append(regions(R.render(scene, seed, form).images["superficial"], um, "angiovue_3mm"))
        print(f"eye {eye} rendered", flush=True)
        del scene
    for form, title in (("all", "rendered: units, every capillary"), ("loss", f"rendered: units, after the loss (number {dev.loss_number:g})")):
        out[title] = {"all regions": table([r for c in rendered[form] for r in c.values()]), "beside the zone": table([r for c in rendered[form] for n, r in c.items() if n != "fovea"])}
    (HERE / "out" / "angiovue_regions.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    for title, groups in out.items():
        for group, t in groups.items():
            print(f"{title} | {group}: " + ", ".join(f"{k} {t[k]['median']:.3g} [{t[k]['q25']:.3g}, {t[k]['q75']:.3g}]" for k in ("skeleton_mm_per_mm2", "density", "ridge_gap_rel") if t[k].get("n")))


if __name__ == "__main__":
    main()
