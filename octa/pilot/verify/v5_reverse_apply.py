"""Step 5, second half: are the numbers of the reverse test (section 7 of the report) what the two weight files give?

    python -I v5_reverse_apply.py

Own code (vlib: own readers, own standardisation, own scores; of the harness only the definition of the network).
The colleague's two weight files (pilot/runs_work/reverse/weights/) are loaded; the threshold of each is chosen
again on the real VALIDATION part of its set (Giarratano files 22-30, OCTA-500 eyes 10441-10450) by the protocol's
rule; then each network is applied to all 128 pictures of each of the six superficial sets, as section 7 says:
the OCTA-500 network on whole pictures against labels/large, the Giarratano network on nine tiles of 91 x 91 px
about the middle (each standardised by its own grey values) and on whole pictures against labels/all.
No ROSE file is opened by this script. No training. Output: out/v5/<net>__<set>.json, out/v5/real__<net>.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

OUT = vlib.OUT / "v5"
REVERSE = vlib.OCTA / "pilot" / "runs_work" / "reverse"
SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
EIGHT = np.ones((3, 3), bool)
TILE = 91


def share(a: np.ndarray, b: np.ndarray) -> float:
    n = np.count_nonzero(a)
    return float(np.count_nonzero(a & b) / n) if n else float("nan")


def stats(rows: list[dict]) -> dict:
    out = {}
    for k in rows[0]:
        if isinstance(rows[0][k], str):
            continue
        v = np.array([r[k] for r in rows if r.get(k) is not None and not np.isnan(r[k])], float)
        if len(v):
            out[k] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": int(len(v))}
    return out


def free_disc(label: np.ndarray) -> float:
    """Radius of the largest disc inside the region that holds no labelled pixel."""
    return float(ndi.distance_transform_edt(np.pad(~label, 1, constant_values=False)).max())


def z_of(image: np.ndarray) -> np.ndarray:
    return (image - image.mean()) / (image.std() + 1e-6)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    nets = {}
    for real, policy in (("octa500_3m", "large"), ("giarratano", "all")):
        model = vlib.net(REVERSE / "weights" / f"real_{real}__unet__s0.pt")
        val = [s for s in vlib.real_dev(real) if s.part == "val"]
        probs = [vlib.probability(model, s) for s in val]
        thr, score, _ = vlib.choose_threshold(probs, val, "dice")
        rec = json.loads((REVERSE / f"train__{real}__unet__s0.json").read_text())
        rows = []
        for p, s in zip(probs, val):
            r = vlib.scores(p >= thr, s)
            r["sid"] = s.sid
            r["free_disc_px"] = free_disc(s.target)
            rows.append(r)
        doc = {"real_set": real, "n": len(val), "ids": [s.sid for s in val], "threshold": [thr, rec["threshold"]], "validation_dice": [score, rec["select_score"]],
               "summary": stats(rows), "per_image": rows}
        if real == "giarratano":
            doc["with_the_zone"] = stats([r for r in rows if r["free_disc_px"] >= 15.0])
            doc["beside_it"] = stats([r for r in rows if r["free_disc_px"] < 15.0])
        (OUT / f"real__{real}.json").write_text(json.dumps(doc, indent=1))
        print(f"{real} network on its real validation part ({len(val)}): threshold {thr} (record {rec['threshold']}), Dice {score:.10f} (record {rec['select_score']:.10f})", flush=True)
        nets[real] = (model, thr)

    for name in SVC6:
        folder = vlib.SETS / name
        ids = vlib.sim_ids(folder)
        # ---- the OCTA-500 network, whole pictures, against labels/large
        path = OUT / f"octa500_3m__{name}.json"
        if not path.exists():
            t0 = time.perf_counter()
            model, thr = nets["octa500_3m"]
            rows = []
            for s in vlib.sim_samples(folder, "large", ids):
                pred = vlib.probability(model, s) >= thr
                r = vlib.scores(pred, s)
                large = s.target
                thick = vlib.sim_mask(folder / "labels" / "thick" / f"{s.sid}.png")
                every = vlib.sim_mask(folder / "labels" / "all" / f"{s.sid}.png")
                sp, sl = vlib.skel(pred), vlib.skel(large)
                far = sp & ~vlib.within(sl, 3.0)
                r.update({"sid": s.sid, "pred_in_large": share(pred, large), "pred_in_thick_not_large": share(pred, thick & ~large),
                          "pred_in_all_only": share(pred, every & ~thick & ~large), "pred_in_nothing": share(pred, ~every & ~thick & ~large),
                          "large_found": share(large, pred), "far_line_share": float(np.count_nonzero(far) / max(1, np.count_nonzero(sp))),
                          "far_on_thick": share(far, thick), "far_on_all_only": share(far, every & ~thick), "far_on_nothing": share(far, ~every & ~thick)})
                rows.append(r)
            path.write_text(json.dumps({"net": "octa500_3m", "set": name, "threshold": thr, "n": len(rows), "summary": stats(rows), "per_image": rows, "time_s": time.perf_counter() - t0}, indent=1))
            s_ = stats(rows)
            print(f"OCTA-500 network on {name}: Dice {s_['dice']['mean']:.3f} +- {s_['dice']['sd']:.3f}, marked/labelled {s_['pred_fraction']['mean']:.3f}/{s_['label_fraction']['mean']:.3f} "
                  f"({time.perf_counter() - t0:.0f} s)", flush=True)
        # ---- the Giarratano network, nine tiles of 91 px and whole pictures, against labels/all
        path = OUT / f"giarratano__{name}.json"
        if not path.exists():
            t0 = time.perf_counter()
            model, thr = nets["giarratano"]
            tiles, whole = [], []
            for s in vlib.sim_samples(folder, "all", ids):
                r = vlib.scores(vlib.probability(model, s) >= thr, s)
                r["sid"] = s.sid
                whole.append(r)
                thick = vlib.sim_mask(folder / "labels" / "thick" / f"{s.sid}.png")
                h, w = s.image.shape
                y0, x0 = (h - 3 * TILE) // 2, (w - 3 * TILE) // 2
                for i in range(3):
                    for j in range(3):
                        sl = (slice(y0 + i * TILE, y0 + (i + 1) * TILE), slice(x0 + j * TILE, x0 + (j + 1) * TILE))
                        t = vlib.S(f"{s.sid}_t{i}{j}", "sim", s.image[sl], s.target[sl], None, np.ones((TILE, TILE), bool))
                        pred = vlib.probability(model, t) >= thr
                        r = vlib.scores(pred, t)
                        lab, th = t.target, thick[sl]
                        cap, extra = lab & ~th, pred & ~lab
                        z = z_of(t.image)
                        r.update({"sid": t.sid, "where": "centre" if (i, j) == (1, 1) else "beside", "precision": share(pred, lab), "recall": share(lab, pred),
                                  "recall_wide": share(lab & th, pred), "recall_capillary": share(cap, pred),
                                  "extra_within_2px_square": share(extra, ndi.binary_dilation(lab, structure=EIGHT, iterations=2)),
                                  "extra_within_2px_diamond": share(extra, ndi.binary_dilation(lab, iterations=2)),
                                  "grey_capillary_found": float(z[cap & pred].mean()) if (cap & pred).any() else float("nan"),
                                  "grey_capillary_missed": float(z[cap & ~pred].mean()) if (cap & ~pred).any() else float("nan")})
                        tiles.append(r)
            doc = {"net": "giarratano", "set": name, "threshold": thr, "tiles": {"n": len(tiles), "all": stats(tiles), "centre": stats([r for r in tiles if r["where"] == "centre"]),
                                                                                   "beside": stats([r for r in tiles if r["where"] == "beside"])},
                   "whole": {"n": len(whole), "summary": stats(whole)}, "time_s": time.perf_counter() - t0}
            path.write_text(json.dumps(doc, indent=1))
            print(f"Giarratano network on {name}: tiles Dice {doc['tiles']['all']['dice']['mean']:.3f} (centre {doc['tiles']['centre']['dice']['mean']:.3f}, beside "
                  f"{doc['tiles']['beside']['dice']['mean']:.3f}); whole {doc['whole']['summary']['dice']['mean']:.3f} ({time.perf_counter() - t0:.0f} s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
