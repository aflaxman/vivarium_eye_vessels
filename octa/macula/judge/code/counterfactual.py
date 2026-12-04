"""Counterfactuals on the records of the rendered pictures (out/widths_rendered.json; no new picture): how many
crossings would stand out on the 1.0 and 1.2 mm circles if the instrument drew (a) the thin vessels dimmer, (b) the
bed as bright and as wide as the real beds are by the same counter, (c) both. The rule of spokes.py: a crossing
stands out when its excess of brightness and of width over the local bed, each in robust SDs and a negative one
counted as nothing, add up to 4 or more. The beds' SDs are left as they are.

    python3 code/counterfactual.py      -> out/counterfactual.json
"""
import json
from pathlib import Path

J = Path(__file__).resolve().parents[1]
rec = json.loads((J / "out" / "widths_rendered.json").read_text())
REAL_BED = {"angiovue_3mm": (0.41, 19.6), "triton_3mm": (0.39, 18.7)}  # median bed brightness (V) and width (um) of real crossings, out/widths_real.json
REAL = {"angiovue_3mm": {1.0: 12.4, 1.2: 13.7}, "triton_3mm": {1.0: 11.9, 1.2: 15.5}}
out = {}
for design in ("spec", "dissolve", "branches"):
    for device in ("angiovue_3mm", "triton_3mm"):
        keys = [k for k in rec if k.startswith(design + "_") and k.endswith(device)]
        block = {}
        for r in (1.0, 1.2):
            row = {"real": REAL[device][r]}
            for name, dim, as_real_bed in (("as rendered", 0.0, False), ("thin ones (under 26 um of apparent width) 0.07 V dimmer", 0.07, False), ("the bed as bright and as wide as the real bed", 0.0, True), ("both", 0.07, True)):
                count = 0
                for k in keys:
                    for c in rec[k]["crossings"]:
                        if abs(c["radius_mm"] - r) > 1e-6 or c["z_brightness"] is None or c["z_width"] is None:
                            continue
                        zb, zw = c["z_brightness"], c["z_width"]
                        if as_real_bed:
                            zb -= (REAL_BED[device][0] - c["bed_brightness"]) / max(c["bed_brightness_sd"], 1e-9)
                            zw -= (REAL_BED[device][1] - c["bed_width_um"]) / max(c["bed_width_sd_um"], 1e-9)
                        if dim and c["width_um"] < 26.0 and c["stands_out"]:
                            zb -= dim / max(c["bed_brightness_sd"], 1e-9)
                        count += (max(zb, 0.0) + max(zw, 0.0)) >= 4.0
                row[name] = round(count / len(keys), 1)
            block[f"{r:.1f} mm"] = row
        out[f"{design} {device}"] = block
(J / "out" / "counterfactual.json").write_text(json.dumps(out, indent=1) + "\n")
for k, v in out.items():
    print(k, json.dumps(v))
