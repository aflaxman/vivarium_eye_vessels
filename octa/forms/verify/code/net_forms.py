"""Does the chosen form make pictures of a NETWORK better or worse than the forms before it?

    python net_forms.py DEVICE [eyes=6001,6002,6003,6004] [seed=1]   -> out/net__DEVICE.jsonl (numbers only)

Round 3's refined networks (octa/round3/combined/networks, 3 mm about the fovea) through the colleagues' tool
(forms.network_scene and forms.acquire, which their test holds equal, pixel for pixel, to version 1's form
"all" and version 2's "vl"), under:
  all         version 1's form: log-normal look, D17, the device's CV, constant and limit; version 1's display
  vl          version 2's form: I1 + I2 at Device.vl's numbers; the display fitted for it
  W-D17 pub   the fit's proposal with D17: law of I2, the fitted CV, the PUBLISHED constant ("stays"); vl's display
  W-I1 pub    the same with I1
  W-D17 fit   D17 with the fitted constant
  W-I1 fit    I1 with the fitted constant
Measured with the project's tested measures (stats.measure of the tool: the judge's and the continuity
measures, the latter at equal length of line) and with the check's own (mystats, keys with "my_").
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMS = HERE.parents[1]
OCTA = FORMS.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(FORMS / "fit" / "code"))
import mystats  # noqa: E402

import fitlib as fl  # noqa: E402
from fitlib import F, stats  # noqa: E402

R = F.R
NETS = OCTA / "round3" / "combined" / "networks"
PROPOSED = {"angiovue_3mm": {"pairs": 1, "cv": {"d17": 0.52, "i1": 0.50}, "b_fit": {"d17": 0.23, "i1": 0.19}, "b_pub": 0.32},
            "triton_3mm": {"pairs": 3, "cv": {"d17": 0.30, "i1": 0.28}, "b_fit": {"d17": 0.59, "i1": 0.48}, "b_pub": 0.50}}  # fmt: skip


def main() -> None:
    device = sys.argv[1]
    opts = dict(a.split("=") for a in sys.argv[2:])
    eyes = opts.get("eyes", "6001,6002,6003,6004").split(",")
    seed = int(opts.get("seed", 1))
    dev = R.device(device)
    vd = R.form_device(dev, "vl")
    um = dev.field_mm * 1000.0 / dev.pixels
    p = PROPOSED[device]
    cases = {
        "all": (F.Form("lognormal", 1, dev.speckle_cv, F.Looks("d17"), dev.looks_max, dev.overlap_b), F.Display.of(dev)),
        "vl": (F.Form("weibull", vd.speckle_pairs, vd.speckle_cv, F.Looks("i1"), vd.looks_max, vd.overlap_b), F.Display.of(vd)),
    }
    for looks in ("d17", "i1"):
        cases[f"W-{looks.upper()} pub"] = (F.Form("weibull", p["pairs"], p["cv"][looks], F.Looks(looks), 8.0, p["b_pub"]), F.Display.of(vd))
        cases[f"W-{looks.upper()} fit"] = (F.Form("weibull", p["pairs"], p["cv"][looks], F.Looks(looks), 8.0, p["b_fit"][looks]), F.Display.of(vd))
    path = HERE.parent / "out" / f"net__{device}.jsonl"
    done = {(r["eye"], r["form"], r["seed"]) for r in fl.load_rows(path)}
    start = time.time()
    with path.open("a") as handle:
        for eye in eyes:
            todo = [label for label in cases if (eye, label, seed) not in done]
            if not todo:
                continue
            net = R.load_network(str(NETS / f"eye{eye}_3mm_fovea"))
            scene = F.network_scene(net, dev)
            print(f"{device} eye {eye}: scene {time.time() - start:.0f} s", flush=True)
            for label in todo:
                form, display = cases[label]
                shot = F.acquire(scene, form, seed, display)
                row = {"eye": eye, "device": device, "form": label, "seed": seed, "describe": form.describe(), "gain_v": shot["gain_v"], "mean_grey": float(shot["image"].mean()),
                       **stats.measure(shot["image"], um, device, True), **{f"my_{k}": v for k, v in mystats.measure(shot["image"], um, True).items()}}  # fmt: skip
                handle.write(json.dumps(row, default=float) + "\n")
                handle.flush()
                print(f"{device} eye {eye} {label}: {time.time() - start:.0f} s", flush=True)
            del scene


if __name__ == "__main__":
    main()
