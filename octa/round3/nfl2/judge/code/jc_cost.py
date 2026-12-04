"""Cost of every build of this judging (nets/*/*.build.json): seconds of make and peak memory by kind of field; the pairs of Q7.
    python jc_cost.py OUT.json"""
import json, sys, re
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
rows = []
for d in ("nfl2", "before", "nfl1"):
    for p in sorted((J / "nets" / d).glob("*.build.json")):
        r = json.loads(p.read_text())
        rows.append(dict(design=d, name=p.name.replace(".build.json", ""), side=r["side"], centre=r["centre"], halo=r.get("halo"), seconds=r["seconds_make"], mb=r["peak_memory_mb"], segments=r.get("segments")))
out = {"builds": len(rows), "by_design_and_side": {}, "rows": rows}
for d in ("nfl2", "before", "nfl1"):
    for side in sorted({r["side"] for r in rows if r["design"] == d}):
        sel = [r for r in rows if r["design"] == d and r["side"] == side and (r["halo"] in (None, 1.0))]
        if sel:
            s, m = [r["seconds"] for r in sel], [r["mb"] for r in sel]
            out["by_design_and_side"][f"{d} {side} mm"] = dict(n=len(sel), seconds=[min(s), float(np.median(s)), max(s)], peak_mb=[min(m), float(np.median(m)), max(m)], heaviest=max(sel, key=lambda r: r["mb"])["name"])
            print(d, side, "mm | n", len(sel), "| seconds min/median/max", [round(v, 1) for v in out["by_design_and_side"][f"{d} {side} mm"]["seconds"]], "| peak MB", [round(v) for v in out["by_design_and_side"][f"{d} {side} mm"]["peak_mb"]], "| heaviest", out["by_design_and_side"][f"{d} {side} mm"]["heaviest"])
big = max(rows, key=lambda r: r["mb"]); slow = max(rows, key=lambda r: r["seconds"])
out["heaviest"], out["slowest"] = big, slow
print("heaviest:", big["design"], big["name"], big["mb"], "MB | slowest:", slow["design"], slow["name"], slow["seconds"], "s")
# the pairs of Q7: the same field with the delivered refined prototype ("before") and with the mended prototype, one after the other
pairs = {}
for r in rows:
    m = re.match(r"^(\d{4}_\w+?)_cost(2?)$", r["name"])
    if m and r["design"] in ("before", "nfl2"):
        pairs.setdefault(m.group(1), {}).setdefault(r["design"], []).append((r["seconds"], r["mb"]))
lines = ["| field | refined prototype (round 1's bed): seconds; peak MB | mended prototype: seconds; peak MB | more seconds; more MB |", "|---|---|---|---|"]
out["pairs"] = {}
for name, pr in sorted(pairs.items()):
    if "before" in pr and "nfl2" in pr:
        bs, bm = np.mean([v[0] for v in pr["before"]]), np.mean([v[1] for v in pr["before"]]); ns, nm = np.mean([v[0] for v in pr["nfl2"]]), np.mean([v[1] for v in pr["nfl2"]])
        out["pairs"][name] = dict(before_seconds=[v[0] for v in pr["before"]], before_mb=[v[1] for v in pr["before"]], now_seconds=[v[0] for v in pr["nfl2"]], now_mb=[v[1] for v in pr["nfl2"]])
        lines.append(f"| {name} | {', '.join(f'{v[0]:.1f}' for v in pr['before'])}; {', '.join(f'{v[1]:.0f}' for v in pr['before'])} | {', '.join(f'{v[0]:.1f}' for v in pr['nfl2'])}; {', '.join(f'{v[1]:.0f}' for v in pr['nfl2'])} | {ns - bs:+.1f} s ({100 * (ns / bs - 1):+.0f} %); {nm - bm:+.0f} MB ({100 * (nm / bm - 1):+.0f} %) |")
(J / "work" / "cost_pairs.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
