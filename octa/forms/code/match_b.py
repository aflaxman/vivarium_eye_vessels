"""The overlap constant at which I1 gives a capillary the mean brightness that D17 gives it at the published
constant: the pair of planted cases that matters most (D17 against I1 at a refitted constant).

    run.sh match_b.py      -> out/matched_b.json

Brightness of a capillary: the mean of the picture before the display (units of V), without floor, at the
pixels of the thin pieces of the layout, over the first six fit layouts of the device's set and four seeds.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import forms as F  # noqa: E402
import layouts as L  # noqa: E402

GRID = (0.005, 0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.50)


def brightness(scene, layout, form) -> float:
    thin = ~layout.per_piece["wide"]
    rows = np.clip(np.floor(0.5 * (layout.ay + layout.by)).astype(int), 0, layout.pixels - 1)[thin]
    cols = np.clip(np.floor(0.5 * (layout.ax + layout.bx)).astype(int), 0, layout.pixels - 1)[thin]
    flat = F.Display(white=3.0, noise=None)
    return float(np.mean([F.acquire(scene, form, seed, flat, floor=False)["linear"][rows, cols].mean() for seed in (1, 2, 3, 4)]))


def main() -> None:
    out = {}
    for name, kind in (("giarratano", "hand"), ("octagon", "self")):
        device = C.EXPORT[name][0]
        base = C.BASE[device]
        target, curve = [], {b: [] for b in GRID}
        for item in L.items(name, "fit")[: 6 if name == "giarratano" else 2]:
            layout = L.load_layout(L.layout_path(name, item["key"], kind))
            scene = F.layout_scene(layout, device, rules=(F.Looks("d17"), F.Looks("i1")))
            target.append(brightness(scene, layout, base))
            for b in GRID:
                curve[b].append(brightness(scene, layout, replace(base, looks=F.Looks("i1"), overlap_b=b)))
        want = float(np.mean(target))
        got = np.array([np.mean(curve[b]) for b in GRID])
        if got.max() >= want >= got.min():
            b_i1 = float(np.exp(np.interp(want, got[::-1], np.log(GRID)[::-1])))
            note = "matched"
        else:
            b_i1 = GRID[0]
            note = f"not reachable: at B {GRID[0]} a capillary under I1 reads {got[0] / want:.3f} of the base's"
        out[device] = {"set": name, "kind": kind, "base_b": base.overlap_b, "base_capillary_v": want, "i1_capillary_v_by_b": dict(zip(map(str, GRID), got.tolist())), "b_i1": round(b_i1, 4), "note": note}
        print(device, json.dumps(out[device]))
    (C.OUT / "matched_b.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
