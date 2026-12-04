"""rd.py PREFIX [...] : the one code (measure/ringdir.py) on networks, one line each, beside the tracings of regions 1 to 30"""
import sys, json
sys.path.insert(0, "measure")
import ringdir as RD
t = json.load(open("work/ringdir_trace.json"))["summary"]
keys = [f"cos2_{lo}_{hi}um" for lo, hi in RD.BANDS]
print("bands um      ", [k[5:-2] for k in keys])
print("tracings 1-30 ", [t[k]["mean_over_pictures"] for k in keys], "+-", [t[k]["sd"] for k in keys])
for pre in sys.argv[1:]:
    r = RD.measure(RD.draw(pre))
    print(pre.split("/")[-1].ljust(14), [round(r[k], 3) if r.get(k) is not None else None for k in keys])
