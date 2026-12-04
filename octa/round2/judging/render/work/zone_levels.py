"""Grey levels inside the avascular zone of real pictures (development parts), pooled over each set:
share of the zone's inner disc at each grey level 0 to 40, and how the grey levels of the whole picture
are spaced. Numbers of sets only.   python -I work/zone_levels.py -> out/zone_levels.json"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import instrument_stats as st
import real_reference as rr
from instrument_stats import ms, rd
from scipy import ndimage as ndi

out = {}
for device in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
    zone_hist = np.zeros(256)
    all_hist = np.zeros(256)
    n = 0
    for item in rr.items(device):
        img = rd.read_grey(item["slabs"]["superficial"]).astype(np.float32)
        valid = rd.valid_mask(device, img.shape)
        wide = ms.wide_vessels(img, item["um"], valid)
        v = wide["V"] if wide is not None else float(np.percentile(ndi.gaussian_filter(img, 0.7)[valid], 99.5))
        zone = ms.avascular_zone(ms.vessel_mask(img, valid, v), item["um"], valid)
        g = np.clip(np.round(img), 0, 255).astype(int)
        all_hist += np.bincount(g[valid], minlength=256)
        if zone["ok"]:
            zone_hist += np.bincount(g[zone["inner"]], minlength=256)
            n += 1
    share = zone_hist / zone_hist.sum()
    whole = all_hist / all_hist.sum()
    out[device] = {
        "pictures_with_a_zone": n,
        "zone_share_at_grey_0_to_40": [round(float(x), 5) for x in share[:41]],
        "zone_share_at_multiples_of_3_up_to_60": float(share[0:61:3].sum() / share[:61].sum()),
        "picture_share_at_multiples_of_3": float(whole[::3].sum()),
        "picture_share_at_grey_0_to_12": [round(float(x), 5) for x in whole[:13]],
    }
    print(device, n, "zone share at grey 0..12:", [round(float(x), 3) for x in share[:13]], "multiples of 3 in the zone:", round(out[device]["zone_share_at_multiples_of_3_up_to_60"], 3), "in the picture:", round(out[device]["picture_share_at_multiples_of_3"], 3), flush=True)
(HERE / "out" / "zone_levels.json").write_text(json.dumps(out, indent=1) + "\n")
