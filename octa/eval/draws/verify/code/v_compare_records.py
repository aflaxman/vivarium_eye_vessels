"""Every record that the checker's queue made (verify/runs) against the builder's record of the same cell (build/runs),
field by field. No PyTorch.

    python -I -B v_compare_records.py  ->  verify/work/v_compare_records.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
BUILD = VERIFY.parent / "build"
MAY_DIFFER = {"eval_time_s", "load_average", "train_time_s", "started_utc", "ended_utc", "wall_s", "written", "written_utc", "addendum"}  # clocks, the load of the machine, and the path of the (identical) addendum


def differences(a, b, path=""):  # noqa: ANN001, ANN201
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if path == "" and k in MAY_DIFFER:
                continue
            if k not in a or k not in b:
                out.append((f"{path}/{k}", "missing on one side", None))
            else:
                out += differences(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"lengths {len(a)} and {len(b)}", None))
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += differences(x, y, f"{path}[{i}]")
    elif a != b:
        size = abs(a - b) if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) else None
        out.append((path, f"{a!r} against {b!r}", size))
    return out


def count_numbers(o) -> int:  # noqa: ANN001
    if isinstance(o, dict):
        return sum(count_numbers(v) for v in o.values())
    if isinstance(o, list):
        return sum(count_numbers(v) for v in o)
    return 1


def main() -> int:
    rows = []
    for p in sorted((VERIFY / "runs").glob("*.json")) + sorted((VERIFY / "runs_plain").glob("*.json")):
        mine = json.loads(p.read_text())
        theirs_path = BUILD / "runs" / p.name
        if not theirs_path.exists():
            rows.append({"name": p.stem, "builder_has_it": False})
            continue
        theirs = json.loads(theirs_path.read_text())
        diff = differences(mine, theirs)
        rows.append({"name": p.stem + (" (the plain run of 16:01)" if p.parent.name == "runs_plain" else ""), "builder_has_it": True, "fields_compared": count_numbers({k: v for k, v in mine.items() if k not in MAY_DIFFER}), "differences": len(diff),
                     "first_differences": [(a, b) for a, b, _ in diff[:8]], "largest_difference_of_a_number": max([s for _, _, s in diff if s is not None], default=0.0),
                     "dice_mine": mine["summary"]["dice"]["mean"], "dice_builder": theirs["summary"]["dice"]["mean"], "threshold_mine": mine["threshold"], "threshold_builder": theirs["threshold"],
                     "losses_same": mine.get("losses") == theirs.get("losses"), "per_image_same": mine["per_image"] == theirs["per_image"],
                     "wider_grid_same": mine.get("wider_grid") == theirs.get("wider_grid"), "code_sha256_same": mine["code_sha256"] == theirs["code_sha256"],
                     "addendum_sha256_same": mine["addendum_sha256"] == theirs["addendum_sha256"], "wall_s_mine": mine["wall_s"], "wall_s_builder": theirs["wall_s"]})
    (VERIFY / "work" / "v_compare_records.json").write_text(json.dumps(rows, indent=1))
    same = [r for r in rows if r.get("builder_has_it") and r["differences"] == 0]
    print(f"{len(rows)} records of mine; {len(same)} are the builder's record in every field compared; fields compared per record: {sorted({r['fields_compared'] for r in rows if r.get('builder_has_it')})}")
    for r in rows:
        if not r.get("builder_has_it") or r["differences"]:
            print("  DIFFERS", json.dumps(r)[:900])
        else:
            print(f"  same  {r['name']}: Dice {r['dice_mine']:.6f}, threshold {r['threshold_mine']}, {r['fields_compared']} values; wall {r['wall_s_mine']} s (builder {r['wall_s_builder']} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
