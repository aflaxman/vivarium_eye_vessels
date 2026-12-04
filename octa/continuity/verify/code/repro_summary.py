"""Table of out/repro.jsonl: the verifier's numbers beside the stored ones, picture by picture and by group."""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in (HERE / "out" / "repro.jsonl").read_text().splitlines()]
def f(x, d=3):
    return "-" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"
lines = ["| picture | rater's share: mine / stored | cubic spline / nearest enlargement | closed at 0.4 W native: mine / stored; 8-neighbours | cut for 15 mm/mm2: mine (their ring) / stored; mine (my ring) | closed share there: mine direct / mine interpolated / stored | free ends per mm at 0.4 W: mine (their ring) / stored; my ring; by threshold | tracer's free ends per mm: mine (their ring) / stored; my ring; share of ends in pieces of up to 4 px |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    m, t = r["mine"], r["theirs"]
    a, b = m["their_ring"], m["my_ring"]
    label = f"{r['name']} {r['device'].split('_')[0]} {r['key']}"
    lines.append(f"| {label} | {f(m['rater'])} / {f(t['rater'])} | {f(m['rater_spline'])} / {f(m['rater_nearest'])} | {f(m['closed_native_0.4'])} / {f(t['closed_native_0.4'])}; {f(m['closed_native_0.4_eight'])} | {f(a['cut15'])} / {f(t['cut15'])}; {f(b['cut15'])} | {f(a['closed_at_cut15_direct'])} / {f(a['closed_at_cut15_interpolated'])} / {f(t['closed_at_cut15_interpolated'])} | {f(a['ends_per_mm_0.4'],1)} / {f(t['ends_per_mm_0.4'],1)}; {f(b['ends_per_mm_0.4'],1)}; {f(a['threshold_ends_per_mm_0.4'],1)} | {f(a['tracer_ends_per_mm'],2)} / {f(t['tracer_ends_per_mm'],2)}; {f(b['tracer_ends_per_mm'],2)}; {f(a['tracer_share_of_ends_in_pieces_up_to_4px'],2)} |")
groups = {}
for r in rows:
    g = f"{r['source']} {r['name']} {r['device'].split('_')[0]}" if r["source"] == "rendered" else f"real {r['name']}"
    groups.setdefault(g, []).append(r)
summary = {}
lines2 = ["| group (n) | rater's share: mine / stored | closed share at the cut for 15 mm/mm2: mine direct / stored (interpolated) | free ends per mm at 0.4 W: mine / stored / by threshold | tracer's free ends per mm: mine / stored |", "|---|---|---|---|---|"]
for g, rr in groups.items():
    med = lambda fn: float(np.nanmedian([fn(r) for r in rr]))
    s = {"n": len(rr), "rater_mine": med(lambda r: r["mine"]["rater"]), "rater_stored": med(lambda r: r["theirs"]["rater"]),
         "closed15_mine_direct": med(lambda r: r["mine"]["their_ring"]["closed_at_cut15_direct"]), "closed15_stored": med(lambda r: r["theirs"]["closed_at_cut15_interpolated"] if r["theirs"]["closed_at_cut15_interpolated"] is not None else np.nan),
         "ends04_mine": med(lambda r: r["mine"]["their_ring"]["ends_per_mm_0.4"]), "ends04_stored": med(lambda r: r["theirs"]["ends_per_mm_0.4"]), "ends04_threshold": med(lambda r: r["mine"]["their_ring"]["threshold_ends_per_mm_0.4"]),
         "tracer_mine": med(lambda r: r["mine"]["their_ring"]["tracer_ends_per_mm"]), "tracer_stored": med(lambda r: r["theirs"]["tracer_ends_per_mm"]),
         "tracer_mine_my_ring": med(lambda r: r["mine"]["my_ring"]["tracer_ends_per_mm"]), "specks_share": med(lambda r: r["mine"]["their_ring"]["tracer_share_of_ends_in_pieces_up_to_4px"])}
    summary[g] = s
    lines2.append(f"| {g} ({s['n']}) | {s['rater_mine']:.3f} / {s['rater_stored']:.3f} | {s['closed15_mine_direct']:.3f} / {s['closed15_stored']:.3f} | {s['ends04_mine']:.1f} / {s['ends04_stored']:.1f} / {s['ends04_threshold']:.1f} | {s['tracer_mine']:.2f} / {s['tracer_stored']:.2f} |")
# agreement over the twenty pictures
def pair(fa, fb):
    a = np.array([fa(r) for r in rows], float); b = np.array([fb(r) if fb(r) is not None else np.nan for r in rows], float)
    ok = np.isfinite(a) & np.isfinite(b)
    return {"n": int(ok.sum()), "r": float(np.corrcoef(a[ok], b[ok])[0, 1]), "median_ratio_mine_over_stored": float(np.median(a[ok] / np.maximum(b[ok], 1e-9))), "max_abs_diff": float(np.max(np.abs(a[ok] - b[ok])))}
agree = {"rater": pair(lambda r: r["mine"]["rater"], lambda r: r["theirs"]["rater"]),
         "closed_native_0.4": pair(lambda r: r["mine"]["closed_native_0.4"], lambda r: r["theirs"]["closed_native_0.4"]),
         "cut15": pair(lambda r: r["mine"]["their_ring"]["cut15"], lambda r: r["theirs"]["cut15"]),
         "closed_at_cut15 (mine direct, stored interpolated)": pair(lambda r: r["mine"]["their_ring"]["closed_at_cut15_direct"], lambda r: r["theirs"]["closed_at_cut15_interpolated"]),
         "ends_per_mm_0.4": pair(lambda r: r["mine"]["their_ring"]["ends_per_mm_0.4"], lambda r: r["theirs"]["ends_per_mm_0.4"]),
         "tracer_ends_per_mm": pair(lambda r: r["mine"]["their_ring"]["tracer_ends_per_mm"], lambda r: r["theirs"]["tracer_ends_per_mm"]),
         "tracer_ends_per_mm (my ring against stored)": pair(lambda r: r["mine"]["my_ring"]["tracer_ends_per_mm"], lambda r: r["theirs"]["tracer_ends_per_mm"]),
         "threshold ends at 0.4 against stored ends at 0.4": pair(lambda r: r["mine"]["their_ring"]["threshold_ends_per_mm_0.4"], lambda r: r["theirs"]["ends_per_mm_0.4"])}
(HERE / "out" / "repro_summary.json").write_text(json.dumps({"groups": summary, "agreement": agree}, indent=1))
(HERE / "out" / "repro_table.md").write_text("\n".join(lines) + "\n\n" + "\n".join(lines2) + "\n")
print("\n".join(lines)); print(); print("\n".join(lines2)); print()
for k, v in agree.items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
