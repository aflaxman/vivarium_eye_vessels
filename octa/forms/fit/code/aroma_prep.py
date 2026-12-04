"""PLEX Elite / AROMA, which stage 1 left at layouts with one lumen: the curve from the excess of a ridge's
width to a lumen for the PLEX preset (the colleague's width_lumens.make_curve, which is written for two
devices; copied here for the third), layouts with lumens from ridge widths for the scans that stage 2 uses
(kind "self_w", saved beside the colleague's layouts), and the statistics of real pictures.

    run.sh aroma_prep.py [fit=6] [check=6] [real=18]
        -> out/width_curve_plex.json, octa/forms/out/layouts/aroma/KEY__self_w.npz, out/real__aroma.jsonl
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L, stats  # noqa: E402

LUMENS = [6.5, 8.0, 10.0, 12.0, 15.0, 18.0, 22.0, 26.0, 30.0]


def make_curve(device: str = "plex_3mm", name: str = "aroma") -> dict:
    p = 200
    rows = 12.0 + 20.0 * np.arange(len(LUMENS)) + 0.3
    lay = F.Layout(p, np.full(len(rows), -2.0), rows, np.full(len(rows), p + 2.0), rows, np.array(LUMENS), np.maximum(50.0, np.array(LUMENS) / 2 + 5), {},
                   {"wide": np.zeros(len(rows), dtype=bool), "stretch": np.arange(len(rows))})  # fmt: skip
    scene = F.layout_scene(lay, device, rules=(C.BASE[device].looks,))
    um = scene.device.pitch_um
    w = np.nanmean([L.stretch_widths(lay, F.acquire(scene, C.BASE[device], seed, C.display_of(name))["image"], um) for seed in (1, 2, 3, 4)], axis=0)
    return {"lumen_um": LUMENS, "ridge_um": w.tolist(), "excess_um": (w - w[0]).tolist()}


def main() -> None:
    opts = dict(a.split("=") for a in sys.argv[1:])
    n_fit, n_check, n_real = int(opts.get("fit", 6)), int(opts.get("check", 6)), int(opts.get("real", 18))
    start = time.time()
    curve = make_curve()
    (fl.OUT / "width_curve_plex.json").write_text(json.dumps({"plex_3mm": {"preset blur": curve}}, indent=1) + "\n")
    print("curve: ridge", np.round(curve["ridge_um"], 1).tolist(), "excess", np.round(curve["excess_um"], 1).tolist(), flush=True)
    fit, check = L.items("aroma", "fit"), L.items("aroma", "check")
    use = {i["key"]: i for i in fl.subset(fit, n_fit) + fl.subset(check, n_check)}
    for key, item in use.items():
        lay = L.load_layout(L.layout_path("aroma", key, "self"))
        new = L.width_lumens(lay, L.rd.read_grey(item["slabs"]["superficial"]), item["um"], curve)
        L.save_layout(L.layout_path("aroma", key, "self_w"), new)
        thin = ~new.per_piece["wide"]
        length = np.hypot(new.bx - new.ax, new.by - new.ay)[thin]
        print(f"{key} ({item['part']}): typical ridge {new.what.get('typical_ridge_um'):.1f} um, mean lumen of thin lines {(length * new.lumen_um[thin]).sum() / length.sum():.2f} um, over 9 um {length[new.lumen_um[thin] > 9].sum() / length.sum():.2f}", flush=True)
    path = fl.OUT / "real__aroma.jsonl"
    done = {r["key"] for r in fl.load_rows(path)}
    real = {i["key"]: i for i in fl.subset(fit, n_real)}
    real.update(use)
    with path.open("a") as handle:
        for key, item in real.items():
            if key in done:
                continue
            row = {"set": "aroma", "key": key, "part": item["part"], "source": "real", **stats.measure(L.rd.read_grey(item["slabs"]["superficial"]), item["um"], "plex_3mm", whole=True)}
            handle.write(json.dumps(row, default=float) + "\n")
            handle.flush()
    print(f"real statistics of {len(real)} pictures; {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
