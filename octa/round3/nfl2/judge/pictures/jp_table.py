"""Second judge of the mended bed: the picture rows as the mean of two acquisitions (noise seeds 1 and 2 of render_v1, form all):
round 1's bed, the first rebuild, the mended bed; eyes 6001 to 6004; superficial slab; beside the real scans (judge B's own
measurement files of OCTAGON healthy eyes on the Triton and AROMA scans graded Good on the PLEX Elite; numbers only), and how far
two acquisitions of one network differ. The quantities are judge B's (pic_table.py), as the first judge copied them row for row.
    python jp_table.py  ->  jp_table.json, jp_table.md"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.argv = sys.argv[:1]
import pic_measure as pm  # noqa: E402

CIRCLES = ("0.60", "0.80", "1.00", "1.20")
def circles(m, key):
    v = [m["spokes"][r][key] for r in CIRCLES if r in m.get("spokes", {}) and m["spokes"][r].get("counted", True) and m["spokes"][r].get(key) is not None and np.isfinite(m["spokes"][r][key])]
    return float(np.mean(v)) if v else None
def cut(m, name, c):
    cuts = m.get("cuts")
    if cuts is None or m.get(name) is None:
        return None
    i = [k for k, x in enumerate(cuts) if abs(x - c) < 1e-9]
    return m[name][i[0]] if i else None
QUANTITIES = [
    ("closed share of the dark ground at the cut that leaves 15 mm/mm2 of line", lambda m: pm.at_length(m, 15.0, "cc_closed"), 3, True),
    ("share of the line in links (pieces between two forks) at 14 mm/mm2", lambda m: pm.at_length_main(m, 14.0, "share_in_links"), 3, True),
    ("alignment between strands in blocks of 300 um at 14 mm/mm2 (1 = all parallel)", lambda m: pm.at_length_main(m, 14.0, "alignment_between_300"), 3, True),
    ("free ends per mm of line at the cut that leaves 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_ends_per_mm"), 1, True),
    ("largest connected piece over all line at 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_largest_piece_share"), 3, True),
    ("cut that leaves 15 mm/mm2 of line (W)", lambda m: pm.at_length(m, 15.0, "cut"), 3, False),
    ("straight lines aimed at the fovea per circle, all crossings", lambda m: circles(m, "spokes_all_crossings"), 2, False),
    ("straight vessels aimed at the fovea per circle, among those that stand out", lambda m: circles(m, "spokes_standing_out"), 2, False),
    ("length of crest line at 0.4 W in the ring (mm/mm2) (NOT at equal length)", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.4), 1, False),
    ("closed share at the cut 0.4 W (NOT at equal length)", lambda m: cut(m, "cc_closed", 0.4), 3, False),
]
EYES = (6001, 6002, 6003, 6004)
DESIGNS = ("r1", "first", "mended")
rows_of = lambda p: [json.loads(line) for line in p.read_text().splitlines()] if p.exists() else []
rendered = rows_of(HERE / "measured_rendered.jsonl")
out, text = {}, []
for device, real_name in (("triton_3mm", "OCTAGON, healthy"), ("plex_3mm", "AROMA, graded Good")):
    real = rows_of(OCTA / "round3" / "judging" / "anatomy_b" / "pictures" / f"measured_real_{device}.jsonl")
    text += [f"### {device}, superficial slab (real: {real_name}, {len(real)} scans; rendered: render_v1, form all, mean of noise seeds 1 and 2; eyes 6001 to 6004)", "",
             "| quantity | real: median (10th to 90th percentile) | round 1's bed, by eye | first rebuild, by eye | mended, by eye | mended less first rebuild: by eye; mean | mended less round 1's: mean | two acquisitions of one network differ by | is the mean nearer to real than the first rebuild's? |", "|---|---|---|---|---|---|---|---|---|"]
    out[device] = {"real_scans": len(real), "rows": []}
    for label, fn, dg, equal in QUANTITIES:
        rv = np.array([v for v in (fn(x["slabs"]["superficial"]) for x in real) if v is not None and np.isfinite(v)], float)
        cell, noise = {}, []
        for design in DESIGNS:
            by = []
            for eye in EYES:
                v = []
                for d in (design, design + "s2"):
                    hit = [x for x in rendered if x["design"] == d and x["device"] == device and int(x["seed"]) == eye]
                    v.append(fn(hit[0]["slabs"]["superficial"]) if hit else None)
                if None not in v:
                    noise.append(abs(v[0] - v[1]))
                good = [x for x in v if x is not None]
                by.append(float(np.mean(good)) if len(good) == 2 else None)
            cell[design] = by
        diff = lambda a, b: [None if p is None or q is None else q - p for p, q in zip(cell[a], cell[b])]
        d_fm, d_rm = diff("first", "mended"), diff("r1", "mended")
        mean = lambda v: float(np.mean([x for x in v if x is not None])) if any(x is not None for x in v) else None
        fmt = lambda v: ", ".join("-" if x is None else f"{x:.{dg}f}" for x in v)
        nz = float(np.mean(noise)) if noise else None
        med = float(np.median(rv)) if len(rv) else None
        nearer = None
        if med is not None and mean(cell["mended"]) is not None and mean(cell["first"]) is not None:
            gain = abs(mean(cell["first"]) - med) - abs(mean(cell["mended"]) - med)
            nearer = "inside the noise" if nz is not None and abs(gain) <= nz else ("nearer" if gain > 0 else "farther")
        real_cell = f"{med:.{dg}f} ({np.percentile(rv, 10):.{dg}f} to {np.percentile(rv, 90):.{dg}f})" if len(rv) else "-"
        fm = mean(d_fm); rm = mean(d_rm)
        text.append(f"| {label} | {real_cell} | {fmt(cell['r1'])} | {fmt(cell['first'])} | {fmt(cell['mended'])} | " + ", ".join("-" if x is None else f"{x:+.{dg}f}" for x in d_fm) + (f"; {fm:+.{dg}f}" if fm is not None else "") +
                    f" | {'-' if rm is None else f'{rm:+.{dg}f}'} | {'-' if nz is None else f'{nz:.{dg}f}'} | {nearer or '-'} |")
        out[device]["rows"].append({"quantity": label, "at_equal_length_of_line": equal, "real": {"median": med, "p10": float(np.percentile(rv, 10)), "p90": float(np.percentile(rv, 90)), "n": int(len(rv))} if len(rv) else None,
                                    **{d: cell[d] for d in DESIGNS}, "means": {d: mean(cell[d]) for d in DESIGNS}, "mended_less_first": d_fm, "mended_less_first_mean": fm, "mended_less_round1_mean": rm,
                                    "two_acquisitions_differ_by": nz, "pairs_of_acquisitions": len(noise), "against_the_first_rebuild": nearer})
    text.append("")
(HERE / "jp_table.json").write_text(json.dumps(out, indent=1) + "\n")
(HERE / "jp_table.md").write_text("\n".join(text) + "\n")
print("\n".join(text))
