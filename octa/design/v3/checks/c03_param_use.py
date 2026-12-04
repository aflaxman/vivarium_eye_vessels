"""Where each parameter of the prototype is read: file and line of every use outside the dictionary itself."""
import json, re, sys
P = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/proto/"
d = json.load(open(sys.argv[1]))
files = {f: open(P + f).read().split("\n") for f in ("field.py", "bedgrow.py", "assemble.py", "wire.py", "sprout.py", "beds.py")}
def uses(name, skip_defs=True):
    out = []
    pat = re.compile(r"""\[["']%s["']\]|\.get\(["']%s["']""" % (re.escape(name), re.escape(name)))
    for f, lines in files.items():
        for i, line in enumerate(lines, 1):
            s = line.strip()
            if s.startswith("PARAMS[") or s.startswith("#"):
                continue
            if f == "beds.py" and i < 230:
                continue
            if pat.search(line):
                out.append(f"{f[:-3]}:{i}")
    return out
print("== PARAMS")
for k in d["PARAMS"]:
    if k == "grow":
        continue
    u = uses(k)
    print(f"{k:24s}", " ".join(u) if u else "NOT READ")
print("== grow.all + GROW + per bed names")
names = set(d["GROW"]) | set(d["PARAMS"]["grow"]["all"])
for b in ("svp", "icp", "dcp"):
    names |= set(d["PARAMS"]["grow"][b])
for k in sorted(names):
    u = uses(k)
    print(f"{k:24s}", " ".join(u) if u else "NOT READ")
