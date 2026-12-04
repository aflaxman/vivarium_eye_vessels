"""Time one run of each network and look at how fast they converge (records named pilot__*)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import experiments as ex  # noqa: E402

which = sys.argv[1]
if which == "sup_unet":
    r = ex.supervised("octa500_3m", "unet", steps=3000, curve_every=500, name="pilot__sup__octa500_3m__unet")
elif which == "sup_frnet":
    r = ex.supervised("octa500_3m", "frnet", steps=1500, curve_every=500, name="pilot__sup__octa500_3m__frnet")
elif which == "sup_g_unet":
    r = ex.supervised("giarratano", "unet", steps=1500, curve_every=250, name="pilot__sup__giarratano__unet")
elif which == "sup_dvc_unet":
    r = ex.supervised("rose1_dvc", "unet", steps=1500, curve_every=500, name="pilot__sup__rose1_dvc__unet")
for c in r["curve"]:
    print(c)
