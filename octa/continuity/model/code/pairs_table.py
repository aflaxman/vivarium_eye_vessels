"""Two acquisitions of one simulated tissue (seeds 1 and 2 of a variant) beside the colleague's real pairs.

    python pairs_table.py     -> out/pairs_table.json, out/pairs_table.md (numbers only)

Rows are the colleague's (run_pairs.one_pair, pairs_local.local). Real values are read from the colleague's
files out/pairs__*.jsonl and out/pairs_local__*.jsonl (Cardiff: Triton, one sampling, weeks apart; AROMA:
PLEX Elite, 3 mm against 6 mm, a minute apart; OCTAGON: Triton, 3 mm against 6 mm).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
REAL = HERE.parents[0] / "real" / "out"
OUT = HERE / "out"
ROWS = [
    ("share of the length at 0.4 W with no line of the other at 0.25 W", lambda r: r["pair"].get("a_not_in_b@0.4_in_0.25"), 3),
    ("of it, in pieces under 30 um", lambda r: r["pair"].get("unmatched_share_in_pieces_under_30um@0.4_in_0.25"), 3),
    ("stretches of 60 um and more absent from the other (after the best move, over chance)", lambda r: (r.get("local") or {}).get("absent"), 3),
    ("length still unmatched along those stretches after the best move", lambda r: (r.get("local") or {}).get("unmatched_after_move"), 3),
    ("correlation of the beading of the two", lambda r: r["pair"].get("beading_correlation"), 3),
    ("correlation of the two pictures, pixel by pixel", lambda r: r["pair"].get("correlation_smooth0"), 3),
    ("free ends per mm of the mean of the two over one, at 0.3 W", lambda r: ratio(r, 0.3), 2),
    ("free ends per mm of the mean of the two over one, at 0.4 W", lambda r: ratio(r, 0.4), 2),
]


def ratio(r, cut):
    a, m = r.get("bed_a"), r.get("bed_mean")
    if not a or not m:
        return None
    i = [k for k, c in enumerate(a["cuts"]) if abs(c - cut) < 1e-9][0]
    return m["by_cut_ends_per_mm"][i] / a["by_cut_ends_per_mm"][i] if a["by_cut_ends_per_mm"][i] else None


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def real_columns(slab):
    cols = {}
    for label, name in (("real: Cardiff (Triton, weeks apart)", "cardiff"), ("real: AROMA (PLEX Elite, 3 against 6 mm, a minute apart)", "aroma"), ("real: OCTAGON (Triton, 3 against 6 mm)", "octagon")):
        rows = [r for r in read(REAL / f"pairs__{name}.jsonl") if r.get("slab") == slab and "pair" in r]
        local = {(r["key"], r["slab"]): r.get("local") for r in read(REAL / f"pairs_local__{name}.jsonl")}
        for r in rows:
            r["local"] = local.get((r["key"], slab))
        if rows:
            cols[label] = rows
    return cols


def cell(rows, f, digits):
    v = np.array([x for x in (f(r) for r in rows) if x is not None and np.isfinite(x)], float)
    if not len(v):
        return "-", None
    text = f"{np.median(v):.{digits}f}" + (f" ({v.std(ddof=1):.{digits}f}; n {len(v)})" if len(v) > 1 else "")
    return text, {"median": float(np.median(v)), "sd": float(v.std(ddof=1)) if len(v) > 1 else None, "n": int(len(v))}


text, data = [], {}
for device in sys.argv[1:] or ("angiovue_3mm", "triton_3mm", "plex_3mm"):
    mine = read(OUT / f"pairs__{device}.jsonl")
    if not mine:
        continue
    for slab in ("superficial", "deep"):
        cols = real_columns(slab)
        for v in sorted({r["variant"] for r in mine}):
            cols[v] = [r for r in mine if r["variant"] == v and r["slab"] == slab]
        text += [f"### {device}, {slab}", "", "| quantity | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
        for label, f, digits in ROWS:
            cells = {name: cell(rows, f, digits) for name, rows in cols.items()}
            text.append(f"| {label} | " + " | ".join(c[0] for c in cells.values()) + " |")
            data.setdefault(f"{device}/{slab}", {})[label] = {name: c[1] for name, c in cells.items()}
        text.append("")
(OUT / "pairs_table.md").write_text("\n".join(text) + "\n")
(OUT / "pairs_table.json").write_text(json.dumps(data, indent=1) + "\n")
print("\n".join(text))
