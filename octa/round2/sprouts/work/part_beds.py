"""Part A of measured.json: the beds at 2 mm nasal by the judge's code (m1). Mine: eight eyes (work/calib8_last.json,
written by calib8.py) and eye 6001 alone; round 1 "units": eye 6001 (work/units_nets/6001_c2)."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import calib as C
import assemble as A
W = C.W
def flat(rows):
    out = {}
    for b, name in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
        r = rows[b]
        out[name] = dict(length_mm_per_mm2=r["L"], loop_wall_to_wall_mean_um2=r["loops"].get("mean_um2"), closedness=r["closed"], lumen_um_mean=r["lumen"]["mean"], lumen_um_sd=r["lumen"]["sd"],
                         vessel_between_junctions_um=r.get("strand_mean_um"), length_over_chord=r.get("tortuosity"), labelled_arteriole_or_venule_share=(r["art"] + r["ven"]) / max(r["L_all"], 1e-9))
    return out
prefix = W / "nets" / "calib_6001"
A.make(6001, (2.0, 0.0), 1.6, 0.4, prefix=prefix)
mine, _ = C.measure(prefix)
units, _ = C.measure(W / "units_nets" / "6001_c2", design="units")
json.dump(dict(eight_eyes=json.load(open(W / "calib8_last.json"))["summary"], eye6001_sprouts=flat(mine), eye6001_units_round1=flat(units)), open(W / "parts" / "beds.json", "w"), indent=1, default=float)
for k, v in (("sprouts 6001", flat(mine)), ("units 6001", flat(units))):
    print(k, {b: {kk: (round(vv, 3) if vv is not None else None) for kk, vv in r.items()} for b, r in v.items()})
