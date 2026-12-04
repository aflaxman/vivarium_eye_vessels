"""The statistics of the real pictures of a set with the tool's stats.measure as it stands now (stage 1's
files of the scans were written before `wide_edge_um` was a statistic).

    run.sh real_stats.py octagon | rose1      -> real__SET.jsonl in fitlib.out_dir(SET) (ROSE-1: restricted; numbers only)
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import L, stats  # noqa: E402

name = sys.argv[1]
device = fl.DEVICE[name]
path = fl.out_dir(name) / f"real__{name}.jsonl"
done = {r["key"] for r in fl.load_rows(path)}
start = time.time()
with path.open("a") as handle:
    for item in L.items(name):
        if item["key"] in done:
            continue
        row = {"set": name, "key": item["key"], "part": item["part"], "source": "real", **stats.measure(L.rd.read_grey(item["slabs"]["superficial"]), item["um"], device, whole=name != "giarratano")}
        handle.write(json.dumps(row, default=float) + "\n")
        handle.flush()
print(f"real {name}: {time.time() - start:.0f} s")
