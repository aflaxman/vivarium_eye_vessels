"""The statistics (stats.measure) of the real pictures of a set, one row per picture.

    run.sh run_real.py giarratano | octagon | aroma | rose1 [limit]     -> out/real__<set>.jsonl

ROSE-1: training folder only; numbers only are written (no image, no per-pixel array).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cases as C  # noqa: E402
import layouts as L  # noqa: E402
import stats  # noqa: E402


def main() -> None:
    name = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    device = C.EXPORT[name][0]
    path = C.OUT / f"real__{name}.jsonl"
    done = {json.loads(line)["key"] for line in path.read_text().splitlines()} if path.exists() else set()
    todo = L.items(name)
    if limit is not None:
        todo = [i for part in ("fit", "check") for i in [j for j in todo if j["part"] == part][: (limit if part == "fit" else limit // 2)]]
    start = time.time()
    with path.open("a") as handle:
        for item in todo:
            if item["key"] in done:
                continue
            picture = L.rd.read_grey(item["slabs"]["superficial"])
            row = {"set": name, "key": item["key"], "part": item["part"], "source": "real", **stats.measure(picture, item["um"], device, whole=name != "giarratano")}
            handle.write(json.dumps(row, default=float) + "\n")
            handle.flush()
    print(f"real {name}: {len(todo)} pictures, {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
