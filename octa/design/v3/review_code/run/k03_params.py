"""Check K3: the prototype's parameters as in force (after every override), each held against the default that
appendix A.2 / A.1 / A.4 of version 3 gives, and where each name is read in the ten core files."""
import json
import re
import sys

import beds
import sprout

proto = sys.argv[1]
core = ["hashing", "tissue", "layers", "plan", "beds", "sprout", "bedgrow", "wire", "field", "assemble"]
source = {n: open(f"{proto}/{n}.py").read() for n in core}
P = beds.PARAMS
G = {b: {**sprout.GROW, **P["grow"]["all"], **P["grow"][b]} for b in ("svp", "icp", "dcp")}


def reads(name):
    out = []
    for mod, text in source.items():
        for m in re.finditer(r"""\[\s*["']%s["']\s*\]|\.get\(\s*["']%s["']""" % (name, name), text):
            line = text.count("\n", 0, m.start()) + 1
            out.append(f"{mod}:{line}")
    return out


print("== names of PARAMS (but grow) that no line of the ten files reads by name")
for name in P:
    if name != "grow" and not reads(name):
        print("  ", name, "=", P[name])
print("== rules of a tip (GROW, grow.all, per bed): value per bed, and where read")
names = sorted(set().union(*[set(g) for g in G.values()]))
for name in names:
    values = [G[b].get(name) for b in ("svp", "icp", "dcp")]
    same = values[0] == values[1] == values[2]
    print(f"   {name:18s} {values[0] if same else values}   read at {reads(name)[:6]}")
print("== the other names of PARAMS, as in force")
for name in P:
    if name != "grow":
        print(f"   {name:22s} {P[name]}")
