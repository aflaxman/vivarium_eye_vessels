"""Is a fit on a tracer's layout circular?  A planted answer.

    python circular.py [truth=d17|i1] [seed=101]   -> out/circular__TRUTH.jsonl (numbers only)

For every Giarratano fit region (1 to 21): the hand layout with lumens from ridge widths (`hand_w`) is rendered
under a KNOWN form and numbers (the truth: the fit's proposed numbers, W-D17 at CV 0.52 and B 0.23, or W-I1 at
0.50 and 0.19; preset smoothing, limit 8, P 1).  The rendering then stands in for a real picture: the
colleagues' tracer draws its lines (layouts.self_layout, as for a real region) and every stretch gets a lumen
from the width of its own ridge in the rendering (layouts.width_lumens with the same curve).  Both layouts,
the true one and the traced one, are then rendered on a grid of (CV, B) under the same form, with a seed
other than the truth's, and measured with mystats.  analyse_circular.py fits the grid.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FORMS = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(FORMS / "fit" / "code"))
import mystats  # noqa: E402

import fitlib as fl  # noqa: E402  (the colleagues' tool: layouts, tracer and rendering)
from fitlib import C, F, L  # noqa: E402

sys.path.insert(0, str(FORMS / "code"))
import width_lumens as WL  # noqa: E402

TRUTH = {"d17": ("d17", 0.52, 0.23), "i1": ("i1", 0.50, 0.19), "ln": ("d17", 0.50, 0.16)}  # "ln": a LOG-NORMAL truth (the fit's ne:LN-D17), fitted with the Weibull form
CVS = (0.32, 0.42, 0.52, 0.62, 0.72)
FACTORS = (0.5, 0.7071, 1.0, 1.4142, 2.0)


def main() -> None:
    opts = dict(a.split("=") for a in sys.argv[1:])
    which = opts.get("truth", "d17")
    truth_seed = int(opts.get("seed", 101))
    looks, cv0, b0 = TRUTH[which]
    name, device = "giarratano", "angiovue_3mm"
    display = C.display_of(name)
    curve = WL.curve_of(device)
    path = HERE.parent / "out" / f"circular__{which}.jsonl"
    done = {r["key"] for r in fl.load_rows(path) if r["what"] == "end"}
    start = time.time()
    make = lambda cv, b: F.Form("weibull", 1, float(cv), F.Looks(looks), 8.0, float(b), 0.0)  # noqa: E731
    with path.open("a") as handle:
        for item in L.items(name, "fit"):
            key, um = item["key"], item["um"]
            assert 1 <= int(key) <= 21
            if key in done:
                continue
            hand = L.load_layout(L.layout_path(name, key, "hand_w"))
            scene_h = F.layout_scene(hand, device, rules=(F.Looks(looks),), keep_cover=False, name=key)
            form0 = make(cv0, b0) if which != "ln" else F.Form("lognormal", 1, float(cv0), F.Looks("d17"), 8.0, float(b0), 0.0)
            truth = F.acquire(scene_h, form0, truth_seed, display, gain_v=fl.gain_of(form0, scene_h.slab[1]))["image"]
            traced = L.self_layout(truth, um, device, what={"set": name, "key": key, "of": "a rendering"}, whole=False)
            traced_w = L.width_lumens(traced, truth, um, curve)
            area = (hand.pixels * um * 1e-3) ** 2
            thin = ~traced_w.per_piece["wide"]
            length = np.hypot(traced_w.bx - traced_w.ax, traced_w.by - traced_w.ay)
            info = {"hand_mm_per_mm2": hand.length_mm(um) / area, "traced_mm_per_mm2": traced_w.length_mm(um) / area,
                    "hand_mean_lumen_um": float((np.hypot(hand.bx - hand.ax, hand.by - hand.ay) * hand.lumen_um).sum() / np.hypot(hand.bx - hand.ax, hand.by - hand.ay).sum()),
                    "traced_mean_lumen_um": float((length * traced_w.lumen_um).sum() / max(length.sum(), 1e-9)), "traced_share_over_9um": float(length[thin & (traced_w.lumen_um > 9)].sum() / max(length[thin].sum(), 1e-9)),
                    "hand_share_over_9um": float(np.hypot(hand.bx - hand.ax, hand.by - hand.ay)[hand.lumen_um > 9].sum() / np.hypot(hand.bx - hand.ax, hand.by - hand.ay).sum())}  # fmt: skip
            handle.write(json.dumps({"key": key, "what": "truth", "kind": "truth", "cv": cv0, "b": b0, "seed": truth_seed, **info, **mystats.measure(truth, um, False)}, default=float) + "\n")
            scene_s = F.layout_scene(traced_w, device, rules=(F.Looks(looks),), keep_cover=False, name=key)
            for kind, scene in (("hand_w", scene_h), ("traced_w", scene_s))[: 1 if opts.get("kinds") == "hand_w" else 2]:
                for cv in CVS:
                    for factor in FACTORS:
                        form = make(cv, b0 * factor)
                        shot = F.acquire(scene, form, 1, display, gain_v=fl.gain_of(form, scene.slab[1]))
                        handle.write(json.dumps({"key": key, "what": "grid", "kind": kind, "cv": cv, "b": b0 * factor, "seed": 1, **mystats.measure(shot["image"], um, False)}, default=float) + "\n")
            handle.write(json.dumps({"key": key, "what": "end", "kind": "end"}) + "\n")
            handle.flush()
            print(f"circular {which} region {key}: {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
