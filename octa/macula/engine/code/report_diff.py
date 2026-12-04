"""Two reports of the package's own command (vnv.report) side by side: the unchanged engine and a variant, on
the same seeds. Each quantity by itself; nothing is added up.

    py.sh code/report_diff.py work/reports/base work/reports/VARIANT [--all] [--out FILE.md]

Anatomy scorecard (49 quantities): mean of the eyes in both, the shift in tolerances of the quantity, the mean
of the differences eye by eye (same seed) with its standard error, the shift over the SD between the eyes of
the unchanged engine, and the class of the mean (within one tolerance of its target, one to two, beyond two)
in both. Image statistics (31): the same with the SD between the 15 real eyes as the unit, and whether the mean
lies inside the real range in both. A row is printed when the shift is at least 0.3 tolerances (0.3 real SD)
or at least 2.5 standard errors of the paired difference, or when its class changes; --all prints every row.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd


def klass(deviation: float) -> str:
    a = abs(deviation)
    return "within 1" if a <= 1 else ("1 to 2" if a <= 2 else "beyond 2")


def compare(base: Path, variant: Path, show_all: bool) -> str:
    lines: list[str] = []
    for part, unit_name in (("anatomy", "tolerance"), ("structure", "real SD")):
        sb = pd.read_csv(base / f"{part}_summary.csv", index_col=0)
        sv = pd.read_csv(variant / f"{part}_summary.csv", index_col=0)
        pb = pd.read_csv(base / f"{part}_per_network.csv", index_col=0)
        pv = pd.read_csv(variant / f"{part}_per_network.csv", index_col=0)
        common = [n for n in pb.index if n in pv.index]
        unit = sb["tolerance"] if part == "anatomy" else sb["real_sd"]
        rows = []
        moved = same = 0
        for q in sb.index:
            if q not in pb.columns:
                continue
            b, v = pb.loc[common, q].astype(float), pv.loc[common, q].astype(float)
            d = (v - b).dropna()
            shift = float(v.mean() - b.mean())
            se = float(d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 else float("nan")
            t = shift / se if se and se > 0 else (0.0 if shift == 0 else float("inf"))
            in_units = shift / float(unit[q]) if float(unit[q]) else float("nan")
            spread = float(b.std(ddof=1))
            if part == "anatomy":
                cb, cv = klass(float(sb.loc[q, "deviation"])), klass(float(sv.loc[q, "deviation"]))
                state_b, state_v = f"{sb.loc[q, 'deviation']:+.2f} ({cb})", f"{sv.loc[q, 'deviation']:+.2f} ({cv})"
            else:
                cb, cv = ("inside" if bool(sb.loc[q, "in_real_range"]) else "OUTSIDE"), ("inside" if bool(sv.loc[q, "in_real_range"]) else "OUTSIDE")
                state_b = f"z {sb.loc[q, 'z']:+.2f}, {cb}, {int(sb.loc[q, 'networks_outside'])} of {int(sb.loc[q, 'n'])} eyes outside"
                state_v = f"z {sv.loc[q, 'z']:+.2f}, {cv}, {int(sv.loc[q, 'networks_outside'])} of {int(sv.loc[q, 'n'])} eyes outside"
            notable = abs(in_units) >= 0.3 or (np.isfinite(t) and abs(t) >= 2.5 and abs(in_units) >= 0.1) or cb != cv
            moved += bool(notable)
            same += bool(shift == 0)
            if notable or show_all:
                rows.append(
                    f"| {q} | {b.mean():.4g} | {v.mean():.4g} | {in_units:+.2f} | {shift:+.3g} +- {se:.2g} ({t:+.1f} se) | {shift / spread if spread else float('nan'):+.2f} | {state_b} | {state_v} |"
                )
        title = "Anatomy scorecard" if part == "anatomy" else "Image statistics"
        lines.append(f"### {title}: {len(sb.index)} quantities, {len(common)} eyes; {moved} rows marked, {same} unchanged to the last digit\n")
        lines.append(f"| quantity | unchanged engine | variant | shift in units of the {unit_name} | paired difference +- se | shift over the SD between eyes | unchanged: where it stands | variant: where it stands |")
        lines.append("|---|---|---|---|---|---|---|---|")
        lines.extend(rows)
        lines.append("")
        if part == "anatomy":
            counts = {name: [sum(klass(float(x)) == k for x in s["deviation"]) for k in ("within 1", "1 to 2", "beyond 2")] for name, s in (("unchanged", sb), ("variant", sv))}
            lines.append(f"Means within one tolerance / one to two / beyond two: unchanged {counts['unchanged']}, variant {counts['variant']} (counts of rows, no score).\n")
        else:
            lines.append(f"Statistics whose mean lies outside the real range: unchanged {int((~sb['in_real_range'].astype(bool)).sum())}, variant {int((~sv['in_real_range'].astype(bool)).sum())}; statistics outside the real range per eye: unchanged {sb['networks_outside'].sum() / sb['n'].max():.1f}, variant {sv['networks_outside'].sum() / sv['n'].max():.1f}.\n")
    return "\n".join(lines)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not a.endswith(".md")]
    text = compare(Path(args[0]), Path(args[1]), "--all" in sys.argv)
    if "--out" in sys.argv:
        Path(sys.argv[sys.argv.index("--out") + 1]).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
