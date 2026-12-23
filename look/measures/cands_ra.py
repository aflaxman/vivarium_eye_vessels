"""Second versions of the dark centre: fewer and thinner arrivals, bare next to the rim, more way along it."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
kb = json.loads((HERE / "mine" / "kb_e.json").read_text())
centre = dict(arrive=1, rim_chords=1, near_wider=0.45, near_mm=0.22, rim_zone=0.20, rim_level=0.95, rim_contrast=0.3,
              ring_off=0.004, ring_wobble=0.003, arrive_um=[8.4, 12.0], arrive_apart_mm=0.17, arrive_gap_mm=0.50,
              arrive_bare_mm=0.16, self_rim_mm=0.10, steer_near=10.0)
for name, one in {"ra_a": dict(kb, **centre), "ra_b": dict(kb, **centre, twig_beads=1, signal_until_um=14.0, self_wind_deg=4.0)}.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(one), encoding="utf-8")
