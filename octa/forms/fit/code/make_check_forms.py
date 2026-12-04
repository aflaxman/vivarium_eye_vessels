"""The forms that are rendered on the check parts of a device: the fitted numbers of every candidate form
(out/fit__DEVICE__real.json), the specification's preset and the renderer update's `vl` as they stand, and, for
the planted test of the choice, the two truths and every form's fit to each (out/fit__DEVICE__A.json, __B.json).

    run.sh make_check_forms.py DEVICE [real=TAG] [A=TAG] [B=TAG]   -> out/check_forms__DEVICE.json
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from run_design import TRUTHS  # noqa: E402

SPEC = {"angiovue_3mm": (0.45, 0.32), "triton_3mm": (0.30, 0.50), "plex_3mm": (0.30, 0.55)}  # the specification's preset: log-normal CV, published constant
VL = {"angiovue_3mm": (0.60, 0.14, 1), "triton_3mm": (0.41, 0.40, 3), "plex_3mm": (0.30, 0.44, 1)}  # the renderer update's `vl`: CV, constant, P


def named(theta: dict) -> dict:
    t = dict(theta)
    if "B" in t:
        t["lnb"] = float(np.log(t.pop("B")))
    return t


def main() -> None:
    device = sys.argv[1]
    opts = dict(a.split("=") for a in sys.argv[2:])
    out = {}
    cv, b = SPEC[device]
    out["spec"] = {"form": "LN-D17", "theta": {"cv": cv, "lnb": float(np.log(b)), "smooth": 0.0}, "what": "the specification's preset as it stands"}
    cv, b, p = VL[device]
    out["vl"] = {"form": "W-I1", "theta": {"cv": cv, "lnb": float(np.log(b)), "smooth": 0.0, "depth": 0.0, "lmax": 8.0, "pairs": float(p)}, "what": "the renderer update's vl as it stands"}
    for target in ("real", "A", "B"):
        path = fl.OUT / f"fit__{device}__{opts.get(target, target)}.json"
        if not path.exists():
            continue
        fits = json.loads(path.read_text())
        for form, rep in fits["forms"].items():
            label = f"fit:{form}" if target == "real" else f"{target}:{form}"
            out[label] = {"form": form, "theta": named({**rep.get("fixed", {}), **rep["theta"]}), "what": f"fitted to {target}", "cost": rep["cost"]}
        if target != "real":
            f, theta = TRUTHS[device][target]
            out[f"truth:{target}"] = {"form": f, "theta": theta, "what": "planted truth"}
    # extra=PREFIX:TAG,PREFIX:TAG: further fits to the real pictures under labels "PREFIX:FORM" (e.g. fit8:real_l8)
    for item in opts.get("extra", "").split(","):
        if not item:
            continue
        prefix, tag = item.split(":")
        path = fl.OUT / f"fit__{device}__{tag}.json"
        if path.exists():
            for form, rep in json.loads(path.read_text())["forms"].items():
                out[f"{prefix}:{form}"] = {"form": form, "theta": named({**rep.get("fixed", {}), **rep["theta"]}), "what": f"fitted to the real pictures, fit {tag}", "cost": rep["cost"]}
    # lumen=LABEL,LABEL: the same numbers with every thin lumen 1 um wider (label "LABEL+1um"): the nuisance, varied
    for label in [l for l in opts.get("lumen", "").split(",") if l in out]:
        out[f"{label}+1um"] = {"form": out[label]["form"], "theta": {**out[label]["theta"], "dlum": 1.0}, "what": out[label]["what"] + ", thin lumens + 1 um"}
    (fl.OUT / f"check_forms__{device}.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out.items():
        print(k, v["form"], {a: round(b, 3) for a, b in v["theta"].items()})


if __name__ == "__main__":
    main()
