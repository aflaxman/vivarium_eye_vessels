"""The fitted numbers of the forms "vl" and "vlb" into vl_numbers.json (which build_module.py writes into the module).

    python -I -B apply_fit.py      reads out/fit_vl_DEVICE.json (the entry "final" of each device), writes vl_numbers.json

Per device: the start values of the continuity experiment (speckle_pairs, repeats; speckle_cv where no fit
has run), what fit_core.py found (out/fit_core_DEVICE.json, "chosen": speckle_cv and overlap_b, fitted together
after the verification of the experiment) and what fit_vl.py found: white, the numbers of each noise zone that
are not those of version 1 (cells_per_um, scale_per_um; PLEX Elite: offset, scale), the amount of the local
background, the residue of tails, the gains of the slabs. Numbers are rounded to four significant digits.
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402  (for the numbers of version 1's devices)
START = {"angiovue_3mm": dict(repeats=2, speckle_cv=0.60, speckle_pairs=1, export="rose1"), "triton_3mm": dict(repeats=4, speckle_cv=0.35, speckle_pairs=3, export="octagon"), "plex_3mm": dict(repeats=4, speckle_cv=0.35, speckle_pairs=3, export="aroma")}
NOISE = ("cells_per_um", "scale_per_um", "offset", "scale")


def four(x: float) -> float:
    return float(f"{x:.4g}")


def main() -> None:
    out = {}
    for name, start in START.items():
        numbers = dict(start)
        core_path = HERE / "out" / f"fit_core_{name}.json"
        core = json.loads(core_path.read_text()).get("chosen") if core_path.exists() else None
        if core:
            numbers["speckle_cv"] = four(core["speckle_cv"])
            numbers["speckle_pairs"] = int(core.get("speckle_pairs", start["speckle_pairs"]))
            if core["overlap_b"] != R.DEVICES[name].overlap_b:
                numbers["overlap_b"] = four(core["overlap_b"])
        first = R.DEVICES[name]  # the fields of version 1 (its `vl` holds the numbers of the forms, not looked at here)
        path = HERE / "out" / f"fit_vl_{name}.json"
        fit = json.loads(path.read_text()) if path.exists() else {}
        if "final" in fit:
            found = fit["final"]["numbers"]
            before = {f"{zone}.{k}": v for zone in ("inner", "outer") for k, v in asdict(getattr(first, f"noise_{zone}")).items()}
            before["local_amount"] = first.local_background[0]
            if found.get("white") is not None:
                numbers["white"] = four(found["white"])
            for zone in ("inner", "outer"):
                moved = {k: four(found[f"{zone}.{k}"]) for k in NOISE if four(found[f"{zone}.{k}"]) != four(before[f"{zone}.{k}"])}
                if moved:
                    numbers[f"noise_{zone}"] = moved
            if four(found["local_amount"]) != four(before["local_amount"]):
                numbers["local_background"] = [four(found["local_amount"]), 60.0]
            numbers["removal_residue"] = four(found["removal_residue"])
            numbers["gain"] = {slab: four(found[f"gain.{slab}"]) for slab in ("superficial", "deep", "all")}
        exports = {start["export"]: {}}
        if name == "angiovue_3mm":
            exports["giarratano"] = {"white": four(fit["export_giarratano"]["white_giarratano"])} if "export_giarratano" in fit else {}
        numbers["exports"] = exports
        out[name] = numbers
    (HERE / "vl_numbers.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
