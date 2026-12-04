"""Print parts of a result file side by side for the three designs: show.py FILE NETWORK KEY [KEY ...]"""
import json
import sys

path, network, keys = sys.argv[1], sys.argv[2], sys.argv[3:]
data = json.load(open(path))


def flat(o, prefix=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{prefix}{k} / ")
    else:
        yield prefix[:-3], o


for key in keys:
    print("=" * 8, key)
    tables = {}
    for design in data:
        node = data[design]
        if network != "-":
            node = node.get(network, {})
        for part in key.split("/"):
            node = node.get(part, {}) if isinstance(node, dict) else {}
        tables[design] = dict(flat(node)) if isinstance(node, dict) else {"": node}
    names = []
    for t in tables.values():
        for k in t:
            if k not in names:
                names.append(k)
    for k in names:
        cells = []
        for design in data:
            v = tables[design].get(k, "-")
            cells.append(f"{v:.4g}" if isinstance(v, float) else json.dumps(v)[:60] if not isinstance(v, str) else v[:60])
        print(f"  {k[-78:]:78s} | " + " | ".join(f"{c:>14s}" for c in cells))
