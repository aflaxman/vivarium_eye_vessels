"""The numbers of a picture for the search on the port: those of the first search and the wide vessels."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probe"))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))


def wide(raw: np.ndarray) -> list[float]:
    from wide_grain import of

    v = of(raw)
    return [v[0], v[2], v[4], v[5], v[6], v[10]]


def numbers2(raw: np.ndarray, reference: np.ndarray, barred=None) -> dict:
    from one_run import numbers_of

    out = numbers_of(raw, reference, barred)
    out["wide"] = wide(raw)
    return out


def targets2() -> tuple[dict, dict, list[str]]:
    keep = HERE / "targets.json"
    if not keep.exists():
        from make_tiles import grey
        from texture import PICTURES

        d = json.loads((HERE.parent / "probe" / "targets.json").read_text())
        rows = np.array([wide(grey(str(PICTURES[n][0]))) for n in ("sacconi", "singer", "terheyden", "zheng")])
        d["mean"]["wide"] = rows.mean(axis=0).tolist()
        d["sd"]["wide"] = np.maximum(rows.std(axis=0, ddof=1), 0.05 * np.abs(rows.mean(axis=0))).tolist()
        d["groups"] = [*d["groups"], "wide"]
        keep.write_text(json.dumps(d))
        print("wide vessels of the prints", np.round(rows, 3).tolist())
    d = json.loads(keep.read_text())
    return {k: np.array(v) for k, v in d["mean"].items()}, {k: np.array(v) for k, v in d["sd"].items()}, d["groups"]


if __name__ == "__main__":
    targets2()
