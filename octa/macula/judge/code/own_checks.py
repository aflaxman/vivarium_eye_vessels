"""Three rows of the harness held against the judge's own code (own_rows.py), for the networks named.

    harness/py.sh code/own_checks.py OUT.json NAME [NAME ...]        NAME: spec_6001, dissolve_6001, ...
Needs out/NAME.json (the harness's result), networks/<design>_eye<seed>, out/flow/NAME__flow.npz (made here by the
judge's flow_solve.py if the harness's run did not keep it) and, for the picture row, the kept pictures.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
J = HERE.parent
sys.path.insert(0, str(HERE))
import own_rows as own  # noqa: E402

SCRATCH = J.parents[2]
ENGINE, KIT, ANATOMY = SCRATCH / "wt" / "engine_pin" / "src", SCRATCH / "octa" / "design" / "kit", SCRATCH / "octa" / "round2" / "judging" / "anatomy" / "code"
EYES = J / "harness" / "work" / "eyes"
UM = {"angiovue_3mm": 3000.0 / 304, "triton_3mm": 3000.0 / 320}
CVB = {"angiovue_3mm": "cv0.6__b0.32", "triton_3mm": "cv0.35__b0.5"}


def main() -> None:
    out_path = Path(sys.argv[1])
    done = json.loads(out_path.read_text()) if out_path.exists() else {}
    for name in sys.argv[2:]:
        design, seed = name.split("_")
        prefix = J / "networks" / f"{design}_eye{seed}"
        harness = json.loads((J / "out" / f"{name}.json").read_text())
        entry = done.get(name, {})
        if "network" not in entry:
            mine = own.network(str(prefix))
            h = harness["network"]
            entry["network"] = {"mine": mine, "harness": {
                "kept length": h["labels"]["kept_length_mm_per_mm2"], "crossings among kept": h["labels"]["crossings_among_kept"], "kept length at 20 um": h["labels"]["kept_length_at_20um_mm_per_mm2"],
                "crossings at 20 um": h["labels"]["crossings_among_kept_at_20um"], "across 1.2 mm: all, 15, 20, 25": [h["circles"]["1.20"][k] for k in ("all", "of 15 um and more", "of 20 um and more", "of 25 um and more")],
                "kept arteries, veins across 1.2 mm": [h["labels"]["kept_across_1.2mm_arteries"], h["labels"]["kept_across_1.2mm_veins"]], "drawn by lumen": list(h["slab"]["drawn_by_lumen_mm_per_mm2"].values()),
                "drawn": h["slab"]["drawn_mm_per_mm2"], "capillaries of the three beds in the slab": h["slab"]["capillaries_mm_per_mm2"], "nerve fibre bed": h["slab"]["nerve_fibre_bed_mm_per_mm2"],
                "places arterial": [h["places"]["arterial"][k] for k in ("per_mm2", "share_on_drawn_vessels_under_15um", "share_on_drawn_vessels_under_20um")],
                "places venous": [h["places"]["venous"][k] for k in ("per_mm2", "share_on_drawn_vessels_under_15um", "share_on_drawn_vessels_under_20um")]}}  # fmt: skip
        if "flow" not in entry and "flow" in harness:
            npz = J / "out" / "flow" / f"{name}__flow.npz"
            if not npz.exists():
                env = dict(os.environ, PYTHONPATH=f"{ENGINE}:{KIT}:{ANATOMY}", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
                subprocess.run(["nice", "-n", "15", "/opt/vev/bin/python", str(ANATOMY / "flow_solve.py"), "judge", name, str(prefix), str(J / "out" / "flow" / f"{name}__again.json"), "--eye-cache", str(EYES), "--save-flow", str(npz)], env=env, check=True, capture_output=True)
            mine = own.flow(str(prefix), str(npz), str(EYES / f"eye{seed}.pkl"))
            entry["flow"] = {"mine": mine, "harness": harness["flow"]["rows"]}
        if "picture" not in entry and "pictures" in harness:
            block = {}
            for device in ("angiovue_3mm", "triton_3mm"):
                png = J / "out" / "pictures" / f"{design}_eye{seed}__as_it_is__{device}__VL__{CVB[device]}__s1.png"
                if not png.exists() or device not in harness["pictures"]["devices"]:
                    continue
                rows = harness["pictures"]["devices"][device]["VL"][0]["rows"]
                cut = rows["the cut that leaves 15 mm/mm2 of line (W)"]
                block[device] = {"mine": own.picture(str(png), UM[device], cut), "harness": {k: rows[k] for k in ("rater's closed share (picture enlarged twice, cut 0.4 W)", "closed share at the cut that leaves 15 mm/mm2 of line", "the cut that leaves 15 mm/mm2 of line (W)")}}
            entry["picture"] = block
        done[name] = entry
        out_path.write_text(json.dumps(done, indent=1) + "\n")
        print(name, "done", flush=True)


if __name__ == "__main__":
    main()
