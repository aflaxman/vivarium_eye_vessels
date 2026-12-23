"""The settings in which candidates differ: python differ.py A.json B.json [...]"""
import json
import sys
from pathlib import Path

given = [json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]]
names = [Path(p).stem for p in sys.argv[1:]]
keys = sorted({k for g in given for k in g})
print(f"{'':22s}" + "".join(f"{n:>30s}" for n in names))
for k in keys:
    values = [json.dumps(g.get(k, "-")) for g in given]
    if len(set(values)) > 1:
        print(f"{k:22s}" + "".join(f"{v:>30s}" for v in values))
