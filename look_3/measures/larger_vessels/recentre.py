"""A design with other centres: python recentre.py DESIGN.json ANSWER.json OUT.json [spread=0.7 of the names that begin with c:]"""
import sys, json
d = json.load(open(sys.argv[1])); a = json.load(open(sys.argv[2])); s = float(next((q[7:] for q in sys.argv[4:] if q.startswith("spread=")), 1.0))
for n, v in a.items():
    q = d["vary"][n]; old = q[1]; q[1] = float(min(max(v, q[3]), q[4])); q[2] = q[2] * s; print(f"{n:32s}{old:10.4f} -> {q[1]:10.4f}")
json.dump(d, open(sys.argv[3], "w"), indent=1)
