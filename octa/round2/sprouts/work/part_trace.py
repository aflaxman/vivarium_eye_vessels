"""Part C of measured.json: the matched measures on drawings of the superficial bed (pen 1.35 pixels, beds 0 and 1,
regions of 0.85 mm as the traced ones): mine on eight eyes, round 1 "units" on eye 6001, against the hand-traced
regions of Giarratano et al. (work/trace_real.json, same code)."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import trace_measure as TM
import renderlib as RL
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/"
PLACES = (("fovea", (0.0, 0.0)), ("nasal", (1.0, 0.0)), ("temporal", (-1.0, 0.0)), ("superior", (0.0, 1.0)), ("inferior", (0.0, -1.0)))
def rows_of(prefixes, loss=None):
    rows = {}
    for name, prefix in prefixes.items():
        nodes, seg, meta, layers = RL.load(prefix)
        if loss is not None:  # the crude loss of renderlib.crude_loss with this share of the capillary length dropped
            seg = seg[RL.crude_loss(nodes, seg, meta.get("seed", 0), dict(share=loss))].reset_index(drop=True)
        for tag, c in PLACES:
            rows[f"{name}_{tag}"] = TM.measure_mask(TM.drawn_mask(nodes, seg, layers, c, pen_px=1.35, beds=(0, 1)))
    return rows
def two(rows):
    return dict(parafovea=TM.summarise([r for k, r in rows.items() if not k.endswith("fovea")]), fovea=TM.summarise([r for k, r in rows.items() if k.endswith("fovea")]))
real = json.load(open(R + "work/trace_real.json"))
mine = two(rows_of({str(s): R + f"networks/eye{s}_3mm_fovea" for s in range(6001, 6009)}))
units = two(rows_of({"6001": R + "work/units_nets/6001_f3"}))
mine1 = two(rows_of({"6001": R + "networks/eye6001_3mm_fovea"}))
lost = two(rows_of({str(s): R + f"networks/eye{s}_3mm_fovea" for s in range(6001, 6009)}, loss=0.3))
out = dict(traced=dict(parafovea=real["without_zone"], fovea=real["with_zone"]), sprouts_eight_eyes=mine, sprouts_eight_eyes_after_crude_loss_of_0p3=lost, sprouts_eye6001=mine1, units_round1_eye6001=units)
json.dump(out, open(R + "work/parts/trace.json", "w"), indent=1)
for where in ("parafovea", "fovea"):
    print(where)
    for k in sorted(real["without_zone" if where == "parafovea" else "with_zone"]):
        r = out["traced"][where][k]
        m, u = mine[where].get(k), units[where].get(k)
        if m is None:
            continue
        flag = "ok" if r["q1"] <= m["median"] <= r["q3"] else ("near" if min(abs(m["median"] - r["q1"]), abs(m["median"] - r["q3"])) <= (r["q3"] - r["q1"]) else "OFF")
        print(f"   {k:46s} traced {r['median']:9.3f} | sprouts {m['median']:9.3f} {flag:4s} | after loss {lost[where][k]['median'] if k in lost[where] else float('nan'):9.3f} | units 6001 {u['median'] if u else float('nan'):9.3f}")
