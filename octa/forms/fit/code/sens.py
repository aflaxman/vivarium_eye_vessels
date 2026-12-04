"""How much of the overlap constant one SD of the brightness of ridges is worth, on the surfaces, at the
fitted numbers (limit held), the other numbers held: d(miss of ridges over V or W) / d(ln B).
    run.sh sens.py"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
import surface as sf  # noqa: E402

out = {}
for device, name, kind in (("angiovue_3mm", "rose1", "self_w"), ("angiovue_3mm", "giarratano", "hand_w"), ("triton_3mm", "octagon", "self_w")):
    fits = json.loads((fl.OUT / f"fit__{device}__real_l8.json").read_text())["forms"]
    rows = fl.load_rows(fl.out_dir(name) / f"design__{name}__{kind}.jsonl")
    for form in ("W-D17", "W-I1"):
        s = sf.Surface(name, kind, form, "real", rows=rows)
        coef = s.coefficients()
        t = dict(fits[form]["theta"])
        full = {**fl.DEFAULT, "pairs": float(fl.START_PAIRS[device]), **fits[form].get("fixed", {}), **{k: v for k, v in t.items() if k != "B"}, "lnb": float(np.log(t["B"]))}
        base = {d: full[d] for d in s.dims}
        res = {}
        for dim, step in (("lnb", 0.1), ("cv", 0.03), ("smooth", 0.03)):
            hi, lo = dict(base), dict(base)
            hi[dim], lo[dim] = base[dim] + step, base[dim] - step
            res[dim] = dict(zip(s.stats, np.round((s.miss(coef, hi)[0] - s.miss(coef, lo)[0]) / (2 * step), 2).tolist()))
        out[f"{name} {form}"] = res
        print(name, form, "B", round(t["B"], 3), "| per unit of ln B:", res["lnb"], "| per unit of CV:", res["cv"], "| per px of smoothing:", res["smooth"])
(fl.OUT / "sensitivities.json").write_text(json.dumps(out, indent=1) + "\n")
