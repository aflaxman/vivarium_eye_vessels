"""Compact side-by-side print: show2.py FILE KEYPATH [--only TEXT] NETWORK [NETWORK ...]
One line per number: the three designs for each network."""
import json
import sys

args = sys.argv[1:]
path, key = args[0], args[1]
only = None
if "--only" in args:
    i = args.index("--only")
    only = args[i + 1].split(",")
    args = args[:i] + args[i + 2 :]
networks = args[2:]
data = json.load(open(path))


def flat(o, prefix=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{prefix}{k} / ")
    else:
        yield prefix[:-3], o


def cell(v):
    if isinstance(v, float):
        return f"{v:.4g}"
    return json.dumps(v)[:22] if not isinstance(v, str) else v[:22]


tables = {}
names = []
for network in networks:
    for design in ("mesh", "units", "growth"):
        node = data.get(design, {})
        if network != "-":
            node = node.get(network, {})
        for part in key.split("/"):
            node = node.get(part, {}) if isinstance(node, dict) else {}
        t = dict(flat(node)) if isinstance(node, dict) else {"": node}
        tables[(network, design)] = t
        for k in t:
            if k not in names:
                names.append(k)
print(f"{'':70s} | " + " || ".join(f"{n[:30]:^32s}" for n in networks))
for k in names:
    if only and not any(o in k for o in only):
        continue
    groups = []
    for network in networks:
        groups.append(" ".join(f"{cell(tables[(network, d)].get(k, '-')):>10s}" for d in ("mesh", "units", "growth")))
    print(f"{k[-70:]:70s} | " + " || ".join(groups))
