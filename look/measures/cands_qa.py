"""The versions with a mended dark centre, on the bed of kb_e and on beds between it and na_c."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
kb = json.loads((HERE / "mine" / "kb_e.json").read_text())
centre = dict(arrive=1, rim_chords=1, near_wider=0.5, near_mm=0.22, rim_zone=0.16, rim_level=0.8, rim_contrast=0.4,
              ring_off=0.004, ring_wobble=0.003)
uneven = dict(self_uneven=0.55, self_ease_mm=0.40, self_deg_sd=13.0, sleeve_patches=0.7, sleeve_patch_mm=0.10,
              sleeve_artery=0.028, sleeve_vein=0.022, sleeve_by_lumen=1.2)
versions = {
    "qa_a": dict(kb, **centre),
    "qa_b": dict(kb, **centre, **uneven, steer=5.0, steer_patches=0.5, period_sd=0.23, between_spread=0.21, patch_mm=0.075,
                 way_sd_deg=13.5, drop_share=0.05),
}
for name, one in versions.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(one), encoding="utf-8")
