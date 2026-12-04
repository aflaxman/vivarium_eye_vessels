"""Two acquisitions of one simulated tissue with the error of registration that real pairs have.

The colleague found the wide vessels of registered real pairs 8 to 10 um apart (about one pixel) and those of
the chain's pairs 3 to 5 um. Here the second acquisition of a rendered pair is moved by a known amount
(bilinear; 0, half a pixel and one pixel along both axes) before the colleague's pair measures
(run_pairs.one_pair, pairs_local.local) are taken, so that the rendered numbers can be held against the real
ones at the real error.

    python pairs_shift.py DEVICE NET VARIANT ...     -> out/pairs_shift.jsonl
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import pairs_local as pl  # noqa: E402
import pictures as pc  # noqa: E402
import run_pairs as rp  # noqa: E402

device, net, variants = sys.argv[1], sys.argv[2], sys.argv[3:]
um = pc.rd.UM[device]
with (HERE / "out" / "pairs_shift.jsonl").open("a") as handle:
    for variant in variants:
        folder = HERE / "work" / "renders" / device / variant
        a = {slab: np.asarray(Image.open(folder / f"{net}__s1__{slab}.png").convert("L")) for slab in ("superficial", "deep")}
        b0 = {slab: np.asarray(Image.open(folder / f"{net}__s2__{slab}.png").convert("L")) for slab in ("superficial", "deep")}
        reg = pc.regions(a["superficial"], um, device)
        for shift in (0.0, 0.5, 1.0):
            b = {slab: np.clip(np.rint(ndi.shift(img.astype(float), (shift, shift), order=1, mode="nearest")), 0, 255).astype(np.uint8) for slab, img in b0.items()}
            pair = rp.one_pair(a, b, um, um, device, None, average=False)
            for slab, entry in pair.items():
                local = pl.local(np.asarray(a[slab], float), np.asarray(b[slab], float), um, reg["ring"])
                row = {"device": device, "net": net, "variant": variant, "slab": slab, "shift_px": shift, "unmatched_0.4_in_0.25": entry["pair"].get("a_not_in_b@0.4_in_0.25"), "beading_correlation": entry["pair"].get("beading_correlation"),
                       "picture_correlation": entry["pair"].get("correlation_smooth0"), "absent_stretches": (local or {}).get("absent"), "unmatched_after_move": (local or {}).get("unmatched_after_move")}
                handle.write(json.dumps(row, default=float) + "\n")
                print(row, flush=True)
