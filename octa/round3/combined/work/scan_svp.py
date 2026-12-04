import sys, json, time
sys.path.insert(0, "judge/code")
import numpy as np
import assemble as A
import netlib as nl, measure_net as MN
def run(tag, params):
    pre = "work/n/scan_svp"
    t = time.time()
    A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix=pre, params=params)
    net = nl.load("combined", "scan", pre)
    s = MN.part_strands(net)["parafoveal_ring_0.5_to_1.4mm"]
    b = MN.part_basic(net)["parafoveal_ring_0.5_to_1.4mm"]["beds"]
    d = MN.part_directions(net)
    out = {}
    for bed in ("superficial", "intermediate", "deep"):
        sb = s["beds"][bed]; th = sb["through_vessels"]
        lw = [v for k, v in th.items() if k.startswith("length_um_weighted")][0]["mean"]
        chord = [v for k, v in sb.items() if k.startswith("length_over_chord_in_space")][0]["mean"]
        out[bed[:5]] = dict(L=round(b[bed]["capillaries_by_calibre_mm_per_mm2"], 1), strand=round(sb["length_um"]["mean"], 1), through=round(lw), over200=round(th["share_of_length_in_through_vessels_longer_than_200um"], 2), chord=round(chord, 3))
    rows = None
    def find(dd, pre=""):
        global rows_found
        for k, v in dd.items():
            if isinstance(v, dict): find(v, pre + k + "/")
            elif "side_by_side" in (pre + k) or "rows" in (pre + k).lower():
                if isinstance(v, (int, float)) and "superficial" in (pre + k): print("     ", (pre + k)[-110:], round(v, 3))
    print(tag, round(time.time() - t, 1), "s", json.dumps(out), "four+", round(s["junctions_off_the_drawn_vessels"]["all"]["share_with_four_or_more_vessels"], 3), flush=True)
    find(d)
import ast
for tag, params in ast.literal_eval(sys.argv[1]):
    run(tag, params)
