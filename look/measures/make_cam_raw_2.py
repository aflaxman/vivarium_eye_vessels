"""raw_beams.json: the trial camera without noise, background and smoothing, for three widths of the beam."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
one = json.loads((HERE / "cams" / "raw.json").read_text())["unsmoothed"]
out = {}
for beam in (7.6, 8.6, 9.6):
    v = copy.deepcopy(one)
    v["beam_fwhm_um"] = beam
    out[f"b{int(10 * beam)}"] = v
(HERE / "cams" / "raw_beams.json").write_text(json.dumps(out), encoding="utf-8")
