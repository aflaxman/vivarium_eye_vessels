import json
d = json.load(open("cache/measure_chan.json"))
tg = dict(nfl=(21.0, 17.4, 4940), rgcl_sipl=(26.9, 22.3, 3954), dipl_sinl=(23.6, 19.6, 5424), dinl=(21.7, 18.0, 6867))
for k in tg:
    rows = [d[s]["field_1mm"]["by_depth"][k] for s in d]
    print(f"{k:10s} L/A {[round(r['length_per_area'], 1) for r in rows]} (target {tg[k][0]})  area% own {[round(100 * r['lumen_area_fraction'], 1) for r in rows]} at 8.3um {[round(100 * r['area_fraction_at_8p3_um'], 1) for r in rows]} (target {tg[k][1]})"
          f"  loops {[r['loops'] for r in rows]} mean {[r['loop_area_mean_um2'] and round(r['loop_area_mean_um2']) for r in rows]} median {[r['loop_area_median_um2'] and round(r['loop_area_median_um2']) for r in rows]} (target {tg[k][2]})  lumen {[round(r['mean_lumen_um'], 2) for r in rows]}")
for s in d:
    print(s, {k: round(v["all"] - v["drawn"], 1) for k, v in d[s]["field_1mm"]["by_label"].items()}, "nfl um", round(d[s]["nfl_um"], 1), "traits", [round(v, 3) for v in d[s]["density_traits"]])
