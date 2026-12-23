"""Which measure goes with the readers' verdicts: every version of every tile test.

    python what_readers_follow.py OUT.json

For a version in a test: how well the readers part it from the real squares (each reader in the own
sense of direction, readers that part nothing are left out), and the measures of its pictures (mean
over its eyes): patch distances (swd.py), and the properties of what_differs.py, branches.py,
trees.py and walls.py as distances from the mean of the prints. Then, over versions, the rank
correlation of each measure with the parting: +1, the farther the measure, the better parted.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import branches  # noqa: E402
import trees  # noqa: E402
import walls  # noqa: E402
import what_differs  # noqa: E402
from make_tiles import grey  # noqa: E402
from swd import ZOOMS, Prints  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402

AS_READ = HERE.parent / "as_read"
JOURNALS = {
    1: AS_READ / "tile_test_1_as_read_20261223t0034z", 2: AS_READ / "tile_test_2_as_read_20261223t0057z",
    3: HERE / "test_3_part.jsonl", 4: AS_READ / "tile_test_4_as_read_20261223t0204z",
    5: AS_READ / "tile_test_5_as_read_20261223t0224z", 6: HERE / "test_6_part.jsonl",
}


def auc(real, sim) -> float:
    real, sim = np.asarray(real, float), np.asarray(sim, float)
    return float(((real[:, None] > sim[None]) + 0.5 * (real[:, None] == sim[None])).mean())


def verdicts(test: int) -> dict[str, tuple[int, int, float]]:
    path = JOURNALS[test]
    if path.is_dir():
        path = next(p for p in path.iterdir() if p.suffix == ".jsonl")
    names, results = {}, {}
    for line in path.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if entry["type"] == "started":
            names[entry["agentId"]] = int(entry["label"].split(":")[0].split()[-1])
        elif entry["type"] == "result" and entry.get("result"):
            results[names[entry["agentId"]]] = entry["result"]
    key = json.loads((HERE / f"test_{test}" / "key" / "key.json").read_text(encoding="utf-8"))
    rows = []
    for reader, result in results.items():
        said = {s["tile"]: s for s in result["squares"]}
        for k in key:
            if k["reader"] == reader and k["tile"] in said:
                s = said[k["tile"]]
                rows.append({**k, "real?": s["call"] == "real", "lean": s["sure"] if s["call"] == "real" else 100 - s["sure"]})
    out: dict[str, list] = {}
    for reader in results:
        mine = [r for r in rows if r["reader"] == reader]
        real = [r["lean"] for r in mine if r["is"] == "real"]
        a = auc(real, [r["lean"] for r in mine if r["is"] != "real"])
        if 0.3 < a < 0.7:
            print("test", test, "reader", reader, f"parts nothing ({a:.2f}), left out")
            continue
        for r in mine:
            if r["is"] != "real":
                one = auc(real, [r["lean"]])
                out.setdefault(r["variant"], []).append((r["real?"] if a > 0.5 else not r["real?"], one if a > 0.5 else 1 - one))
    return {v: (len(x), int(sum(p for p, _ in x)), float(np.mean([o for _, o in x]))) for v, x in out.items()}


def main() -> None:
    prints = Prints()
    reference = grey(str(REAL / "terheyden.png"))
    groups = {"differs": what_differs.measures if hasattr(what_differs, "measures") else what_differs.properties,
              "branches": branches.measures, "trees": trees.measures, "walls": walls.measures}
    real = {g: [f(str(p), reference, b) for _, (p, b) in PICTURES.items()] for g, f in groups.items()}
    scale = {g: {k: (np.nanmean([r[k] for r in rs]), np.nanstd([r[k] for r in rs], ddof=1)) for k in rs[0]} for g, rs in real.items()}
    cache: dict[str, dict[str, float]] = {}

    def of(path: str) -> dict[str, float]:
        if path not in cache:
            d = {f"patch {10 * z:.0f}um": v for z, v in zip(ZOOMS, prints.of_picture(path))}
            d["patch, all sizes"] = float(np.mean(list(d.values())))
            for g, f in groups.items():
                one = f(path, reference, None)
                for k, (m, s) in scale[g].items():
                    d[f"{g}: {k}"] = min(abs(one[k] - m) / max(s, 0.02 * abs(m), 1e-9), 8.0)
            cache[path] = d
        return cache[path]

    table = []
    for test in JOURNALS:
        spec = json.loads((HERE / f"spec_{test}.json").read_text(encoding="utf-8"))
        for v, (n, passed, parted) in sorted(verdicts(test).items()):
            paths = [of_eye[v] for of_eye in spec["eyes"].values() if v in of_eye]
            many = [of(p) for p in paths]
            mean = {k: float(np.nanmean([m[k] for m in many])) for k in many[0]}
            table.append({"test": test, "version": v, "squares": n, "passed": passed, "parted": parted, "measures": mean})
    print(f"\n{'test':>4s} {'version':22s}{'squares':>8s}{'passed':>8s}{'parted':>8s}{'patch 10':>10s}{'14':>7s}{'20':>7s}{'28':>7s}{'all':>7s}")
    for t in sorted(table, key=lambda t: t["parted"]):
        m = t["measures"]
        print(f"{t['test']:4d} {t['version']:22s}{t['squares']:8d}{t['passed']:8d}{t['parted']:8.2f}{m['patch 10um']:10.2f}{m['patch 14um']:7.2f}{m['patch 20um']:7.2f}{m['patch 28um']:7.2f}{m['patch, all sizes']:7.2f}")
    y = np.array([t["parted"] for t in table])
    rank = []
    for k in table[0]["measures"]:
        x = np.array([t["measures"][k] for t in table])
        rank.append((float(spearmanr(x, y).statistic), k))
    rank.sort(reverse=True)
    print("\nrank correlation with the parting, over", len(table), "versions: the 30 highest and the 12 lowest")
    for r, k in rank[:30] + [(float("nan"), "...")] + rank[-12:]:
        print(f"{r:7.2f}  {k}")
    Path(sys.argv[1]).write_text(json.dumps({"table": table, "rank": rank}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
