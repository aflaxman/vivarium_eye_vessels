"""Two acquisitions of one simulated tissue with a registration error of the size real pairs have.

Real registered pairs keep their wide vessels 8 to 10 um apart (the colleague; the chain's pairs 2 to 5 um).
A rigid shift is undone by the colleague's registration (code/pairs_shift.py showed that: nothing changed).
Here the second acquisition is warped by a smooth random displacement (white noise smoothed with 12 px, scaled
to a given RMS per axis; bilinear), which that registration (similarity and a quadratic warp over 25 blocks)
cannot take out; the pair measures are then the colleague's (run_pairs.one_pair, pairs_local.local), and the
distance that is left between the wide vessels is printed with them.

    python pairs_warp.py DEVICE NET VARIANT ...      -> out/pairs_warp.jsonl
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


def warp(img: np.ndarray, rms_px: float, seed: int) -> np.ndarray:
    if rms_px <= 0:
        return img
    rng = np.random.default_rng(seed)
    fields = []
    for _ in range(2):
        f = ndi.gaussian_filter(rng.standard_normal(img.shape), 12.0, mode="wrap")
        fields.append(f / f.std() * rms_px)
    rr, cc = np.indices(img.shape, dtype=float)
    out = ndi.map_coordinates(img.astype(float), [rr + fields[0], cc + fields[1]], order=1, mode="nearest")
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


with (HERE / "out" / "pairs_warp.jsonl").open("a") as handle:
    for variant in variants:
        folder = HERE / "work" / "renders" / device / variant
        a = {slab: np.asarray(Image.open(folder / f"{net}__s1__{slab}.png").convert("L")) for slab in ("superficial", "deep")}
        b0 = {slab: np.asarray(Image.open(folder / f"{net}__s2__{slab}.png").convert("L")) for slab in ("superficial", "deep")}
        reg = pc.regions(a["superficial"], um, device)
        for rms in (0.0, 1.0, 1.5):
            b = {slab: warp(img, rms, 77) for slab, img in b0.items()}
            pair = rp.one_pair(a, b, um, um, device, None, average=False)
            for slab, entry in pair.items():
                local = pl.local(np.asarray(a[slab], float), np.asarray(b[slab], float), um, reg["ring"])
                row = {"device": device, "net": net, "variant": variant, "slab": slab, "warp_rms_px": rms, "wide_vessels_apart_um": entry["registration"].get("wide_centre_line_distance_um"),
                       "unmatched_0.4_in_0.25": entry["pair"].get("a_not_in_b@0.4_in_0.25"), "beading_correlation": float(entry["pair"].get("beading_correlation")),
                       "picture_correlation": entry["pair"].get("correlation_smooth0"), "absent_stretches": (local or {}).get("absent"), "unmatched_after_move": (local or {}).get("unmatched_after_move")}
                handle.write(json.dumps(row, default=float) + "\n")
                print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
