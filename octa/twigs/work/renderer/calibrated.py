"""The devices of the frozen renderer with the numbers that its calibration found (out/calibration_DEVICE.json
of round2/judging/render, copied here), put in exactly as its work/apply_calibration.py writes them into the
module: the two noise zones, the residue of tails, the display white where one was fitted, the loss number;
rounded to four significant digits as there."""
from __future__ import annotations

import json
from pathlib import Path

import octa_render as R

HERE = Path(__file__).resolve().parent


def _g(x: float) -> float:
    return float(f"{float(x):.4g}")


def device(name: str) -> R.Device:
    data = json.loads((HERE / f"calibration_{name}.json").read_text())
    found = data["floor"]["found"]
    number = float(data.get("loss", {}).get("loss_number", found.get("loss_number", 0.0)))

    def noise(zone: str) -> R.Noise:
        slow = found[f"{zone}.corr_slow_px"]
        fast = found[f"{zone}.corr_px"]
        return R.Noise(found[f"{zone}.family"], _g(found[f"{zone}.scale"]), _g(found[f"{zone}.offset"]), _g(found[f"{zone}.cells_min"]), _g(found[f"{zone}.cells_per_um"]), _g(fast), None if abs(slow - fast) <= 1e-9 else _g(slow))

    changes = {"noise_inner": noise("inner"), "noise_outer": noise("outer"), "removal_residue": _g(found["removal_residue"]), "loss_number": _g(number)}
    if found.get("white") is not None:
        changes["white"] = _g(found["white"])
    return R.device(name, **changes)
