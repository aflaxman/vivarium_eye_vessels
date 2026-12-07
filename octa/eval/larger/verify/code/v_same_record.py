"""Hold a record that the checker trained again against the build's record of the same cell: every leaf value."""
import json, sys
from pathlib import Path

V = Path(__file__).resolve().parent.parent
B = V.parent / "build"
ALLOWED = ("eval_time_s", "load_average", "train_time_s", "s_per_step", "started_utc", "ended_utc", "wall_s", "load_average_at_start", "load_average_at_end", "written", "written_utc",
           "addendum", "init_weights/file", "init_weights/record")  # the clock, seconds, the load of the machine, and paths of the copy

def leaves(v, path=""):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from leaves(x, f"{path}/{k}" if path else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from leaves(x, f"{path}[{i}]")
    else:
        yield path, v

rows = []
for mine in sorted((V / "runs").glob("larger__f*.json")) + sorted((V / "runs").glob("larger__s*.json")) + sorted((V / "runs").glob("larger__zero*.json")):
    theirs = B / "runs" / mine.name
    a, b = dict(leaves(json.loads(mine.read_text()))), dict(leaves(json.loads(theirs.read_text())))
    differ = sorted(k for k in set(a) | set(b) if a.get(k, "<missing>") != b.get(k, "<missing>") or (k in a) != (k in b))
    other = [k for k in differ if not k.startswith(ALLOWED) and k not in ALLOWED]
    r = json.loads(mine.read_text())
    rows.append({"record": mine.name, "values": len(a), "values_in_the_builds": len(b), "differ": len(differ), "differ_other_than_clock_seconds_load_paths": other,
                 "the_ones_that_differ": differ, "dice_mean": r["summary"]["dice"]["mean"], "threshold": r["threshold"], "loss_last": r.get("loss_last"),
                 "losses_equal": a.get("losses[0]") == b.get("losses[0]") and all(a.get(f"losses[{i}]") == b.get(f"losses[{i}]") for i in range(len(r.get("losses") or []))),
                 "n_losses": len(r.get("losses") or []), "code_sha256_equal": r["code_sha256"] == json.loads(theirs.read_text())["code_sha256"],
                 "addendum_sha256": r["addendum_sha256"], "started_utc": r["started_utc"], "ended_utc": r["ended_utc"], "wall_s": r["wall_s"], "wall_s_build": json.loads(theirs.read_text())["wall_s"]})
    print(f"{mine.name}: {len(a)} values, {len(differ)} differ, {len(other)} of them other than clock, seconds, load or paths {other[:8]}")
    print(f"     differ: {differ}")
json.dump(rows, open(V / "retrained_check.json", "w"), indent=1)
