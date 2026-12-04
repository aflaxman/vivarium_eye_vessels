"""Tables of the check's own statistics: every label against the real pictures of the part, and against a
planted truth (one rendering of a label with a seed that the candidates do not use).

    python analyse_mine.py SET KIND [tag=TAG] [truth_seed=4] [planted=ne:W-D17,ne:W-I1,ne:LN-D17]
        -> out/mine__SET__KIND[__TAG].md, .json

A miss is the mean over the pictures of (rendered, mean of its seeds) - (real of the same picture); SE is the
SD of those differences over the root of their number; SD is the SD of the statistic between the real pictures.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
STATS = ("ridge_over_W", "ridge_over_Vs", "ridge_fwhm_um", "beading", "bead_r1", "wide_grain", "cut15_over_W", "ends_per_mm", "closed_share")


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def table(rows: list[dict], truth: tuple | None, seeds_of: dict) -> dict:
    """truth None: the real pictures; else (variant, label, seed) of the rendering that stands in for them."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["variant"], r["label"], r["seed"])][r["key"]] = r
    real = by[("real", "real", 0)] if truth is None else by[truth]
    keys = sorted(real)
    out = {}
    for (variant, label), seeds in sorted(seeds_of.items()):
        entry = {}
        for s in STATS:
            diffs, reals = [], []
            for key in keys:
                vals = [by[(variant, label, seed)][key].get(s) for seed in seeds if key in by[(variant, label, seed)]]
                vals = [v for v in vals if v is not None and np.isfinite(v)]
                ref = real[key].get(s)
                if vals and ref is not None and np.isfinite(ref):
                    diffs.append(float(np.mean(vals)) - ref)
                    reals.append(ref)
            if len(diffs) >= 3:
                d = np.array(diffs)
                se = float(d.std(ddof=1) / np.sqrt(len(d)))
                sd = float(np.std(reals, ddof=1))
                entry[s] = {"n": len(d), "real_mean": float(np.mean(reals)), "rendered_mean": float(np.mean(reals) + d.mean()), "miss": float(d.mean()), "se": se, "in_se": float(d.mean() / se) if se > 0 else None, "in_sd": float(d.mean() / sd) if sd > 0 else None}
        out[f"{variant}|{label}"] = entry
    return out


def show(title: str, result: dict, stats: tuple) -> str:
    lines = [f"### {title}", "", "| label | " + " | ".join(stats) + " |", "|---|" + "---|" * len(stats)]
    first = next(iter(result.values()))
    lines.append("| (real mean) | " + " | ".join(f"{first[s]['real_mean']:.3f}" if s in first else "-" for s in stats) + " |")
    for label, entry in result.items():
        cells = []
        for s in stats:
            if s in entry and entry[s]["in_se"] is not None:
                e = entry[s]
                cells.append(f"{e['miss']:+.3f} ({e['in_se']:+.1f} SE; {e['in_sd']:+.2f} SD)")
            else:
                cells.append("-")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    name, kind = sys.argv[1], sys.argv[2]
    opts = dict(a.split("=") for a in sys.argv[3:])
    stem = f"mine__{name}__{kind}" + (f"__{opts['tag']}" if "tag" in opts else "")
    source = OUT if name != "rose1" else HERE.parents[2] / "restricted" / "forms" / "verify"  # ROSE-1: rows per scan stay restricted; means over scans are written to out/
    rows = load(source / f"{stem}.jsonl")
    if "with" in opts:  # the real rows of another file of the same set (variants file)
        rows += [r for r in load(OUT / opts["with"]) if r["variant"] in ("real", "base")]
    truth_seed = int(opts.get("truth_seed", 4))
    seen = defaultdict(set)
    for r in rows:
        if r["variant"] != "real":
            seen[(r["variant"], r["label"])].add(r["seed"])
    stats = tuple(s for s in STATS if any(r.get(s) is not None for r in rows))
    text = [f"# {stem}: the check's own statistics", ""]
    result = {"real": table(rows, None, {k: sorted(v - ({truth_seed} if "planted" in opts else set())) for k, v in seen.items()})}
    text.append(show("Against the real pictures (miss; in SE of the pairs; in SD between real pictures)", result["real"], stats))
    for label in [p for p in opts.get("planted", "").split(",") if p]:
        if truth_seed not in seen[("base", label)]:
            continue
        candidates = {k: sorted(v - {truth_seed}) for k, v in seen.items() if k[0] == "base"}
        result[f"planted {label}"] = table(rows, ("base", label, truth_seed), candidates)
        text.append(show(f"Planted: the rendering of {label} with seed {truth_seed} stands in for the real pictures", result[f"planted {label}"], stats))
    (OUT / f"{stem}.md").write_text("\n".join(text))
    (OUT / f"{stem}.json").write_text(json.dumps(result, indent=1) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
