"""A network with other parameters: python variant.py SEED SIDE OUT_PREFIX 'python dict of parameters' [cx cy]"""
import ast, json, sys, time
import assemble as A
seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
params = ast.literal_eval(sys.argv[4])
centre = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0.0, 0.0)
t = time.time()
res = A.make(seed, centre, side, 0.4, prefix=prefix, params=params)
import interchange as ix
lpa = ix.length_per_area(res["nodes"], res["segments"], centre, side)
cap = lpa[lpa["kind"] == 3].set_index("bed")["mm_per_mm2"].round(1).to_dict()
print(json.dumps(dict(seconds=round(time.time() - t, 1), beds=res["meta"]["beds"], capillary_mm_per_mm2=cap, taken=res["meta"]["taken_out_mm"])))
