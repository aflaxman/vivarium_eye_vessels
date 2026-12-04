"""The papers' measures over the eyes: from rec/holes/e*.json and e*.npz (jd_holes.py) to work/holes_summary.json and
work/holes_tables.md. The papers' numbers are those of the coordinator's note of 12:34 (I read none of the papers).
python jd_holesum.py"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
STATES = ("delivered", "bedfirst", "after", "after+bed0")
NAMES = {"delivered": "delivered", "bedfirst": "order B", "after": "order A", "after+bed0": "order A + round 1's bed 0 laid over (probe)"}
PAPER = {"whole image (6 x 6 mm)": (9.85, 8.32, 54827), "centre (1 mm circle)": (38.05, 34.83, 24617), "inner ring inferior": (4.41, 19.5, 4507), "inner ring superior": (4.80, 20.8, 4995), "inner ring nasal": (7.08, 23.8, 7410),
         "inner ring temporal": (10.67, 31.6, 9948), "outer ring inferior": (3.83, 18.0, 8524), "outer ring superior": (4.62, 19.8, 9904), "outer ring nasal": (0.68, 6.1, 2248), "outer ring temporal": (18.58, 43.1, 28235)}


def ms(values, digits=2):
    v = np.asarray([x for x in values if x is not None], float)
    if len(v) == 0:
        return "-"
    return f"{v.mean():.{digits}f} ({v.min():.{digits}f} to {v.max():.{digits}f})"


def main() -> None:
    records = {int(p.stem[1:]): json.loads(p.read_text()) for p in sorted((J / "rec" / "holes").glob("e*.json"))}
    eyes = sorted(records)
    out: dict = {"eyes": eyes}
    lines = [f"# The holes in the papers' terms, {len(eyes)} eyes {eyes}, 6 mm at the fovea (code/jd_holesum.py)\n",
             "Every number is the mean of the eyes (least to most). The papers' numbers are of PICTURES and are those of the coordinator's note of 12:34.\n"]
    # ---- deficits
    lines.append("\n## Deficits: regions farther than 30 um from the nearest centre line (after Jeremic and others 2025; on the graph)\n")
    for view, what in (("bed1", "the superficial bed alone, with the drawn vessels"), ("slab", "the superficial slab to the boundary of IPL and INL (bed 0 where the network has one, bed 1, the upper half of the intermediate bed, drawn vessels)"),
                       ("slab15", "the slab to 15 um below that boundary (nearly all of the intermediate bed too)")):
        lines.append(f"\n### view: {what}\n")
        states = [s for s in STATES if all(s in records[e]["views"][view] for e in eyes)]
        lines.append("| region | the paper (pictures, group 0): share % / per mm2 / mean of the ten largest um2 | " + " | ".join(f"{NAMES[s]}: share % ; per mm2 ; mean of the ten largest um2" for s in states) + " |")
        lines.append("|---|---|" + "---|" * len(states))
        block = {}
        for region, paper in PAPER.items():
            cells = []
            for s in states:
                d = [records[e]["views"][view][s]["deficits"][region] for e in eyes]
                block.setdefault(region, {})[s] = {"share_%": [float(np.mean([x["share_beyond_30um_%"] for x in d])), float(np.min([x["share_beyond_30um_%"] for x in d])), float(np.max([x["share_beyond_30um_%"] for x in d]))],
                                                    "per_mm2": float(np.mean([x["deficits_per_mm2"] for x in d])), "ten_largest_um2": float(np.mean([x["mean_of_the_ten_largest_um2"] for x in d])),
                                                    "largest_um2: mean, most": [float(np.mean([x["largest_um2"] for x in d])), float(np.max([x["largest_um2"] for x in d]))],
                                                    "deficits_above_28000um2: mean, most": [float(np.mean([x["deficits_above_28000um2"] for x in d])), int(np.max([x["deficits_above_28000um2"] for x in d]))]}
                cells.append(f"{ms([x['share_beyond_30um_%'] for x in d])} ; {np.mean([x['deficits_per_mm2'] for x in d]):.1f} ; {np.mean([x['mean_of_the_ten_largest_um2'] for x in d]):,.0f}")
            lines.append(f"| {region} | {paper[0]} / {paper[1]} / {paper[2]:,} | " + " | ".join(cells) + " |")
        out.setdefault("deficits", {})[view] = block
        lines.append("")
        lines.append("Deficits larger than 28,000 um2 (the mean of the ten largest of the paper's outer temporal ring) per region, mean of the eyes (most): " + "; ".join(
            f"{NAMES[s]}: " + ", ".join(f"{region.replace('ring ', '')} {block[region][s]['deficits_above_28000um2: mean, most'][0]:.1f} ({block[region][s]['deficits_above_28000um2: mean, most'][1]})" for region in PAPER if region != "centre (1 mm circle)")
            for s in states))
    # ---- spaces within 1 mm (Terada), by distance (Krawitz), ten largest (Schottenhamml)
    lines.append("\n## Closed spaces within 1 mm of the fovea, the space of the zone left out (after Terada and others 2022: 542 spaces (473 to 623), mean area 1,790 um2 (1,280 to 2,160), largest of one eye 0.017 mm2, spaces above 0.03 mm2: none in at least half of the eyes, 3 or 4 in about a quarter)\n")
    lines.append("| view | mask | state | spaces | mean area um2 | largest mm2 | above 0.02 mm2 | above 0.03 mm2 (eyes with one) |")
    lines.append("|---|---|---|---|---|---|---|---|")
    terada = {}
    for view in ("bed1", "slab", "slab15"):
        for mask in ("picture", "graph"):
            for s in STATES:
                if not all(s in records[e]["views"][view] for e in eyes):
                    continue
                d = [records[e]["views"][view][s][mask]["within_1mm_of_the_fovea"] for e in eyes]
                terada[f"{view}|{mask}|{s}"] = {"spaces": float(np.mean([x["spaces"] for x in d])), "mean_area_um2": float(np.mean([x["mean_area_um2"] for x in d])), "largest_mm2: mean, most": [float(np.mean([x["largest_mm2"] for x in d])), float(np.max([x["largest_mm2"] for x in d]))],
                                                 "above_0.03: mean, eyes with one": [float(np.mean([x["above_0.03mm2"] for x in d])), int(sum(x["above_0.03mm2"] > 0 for x in d))]}
                lines.append(f"| {view} | {mask} | {NAMES[s]} | {ms([x['spaces'] for x in d], 0)} | {ms([x['mean_area_um2'] for x in d], 0)} | {ms([x['largest_mm2'] for x in d], 4)} | {ms([x['above_0.02mm2'] for x in d], 1)} | "
                             f"{ms([x['above_0.03mm2'] for x in d], 1)} ({sum(x['above_0.03mm2'] > 0 for x in d)} of {len(d)}) |")
    out["spaces within 1 mm"] = terada
    lines.append("\n## Closed spaces of the 6 mm field (no paper gives this; for where the holes lie)\n")
    lines.append("| view | mask | state | spaces above 0.03 mm2 | above 0.05 mm2 | the largest mm2 | mean of the ten largest mm2 |")
    lines.append("|---|---|---|---|---|---|---|")
    for view in ("bed1", "slab", "slab15", "all"):
        for mask in ("picture",):
            for s in STATES:
                if not all(s in records[e]["views"][view] for e in eyes):
                    continue
                d = [records[e]["views"][view][s][mask]["in_the_6mm_field"] for e in eyes]
                out.setdefault("spaces in the 6 mm field", {})[f"{view}|{mask}|{s}"] = {k: float(np.mean([x[k] for x in d])) for k in ("above_0.03mm2", "above_0.05mm2", "largest_mm2", "mean_of_the_ten_largest_mm2")}
                lines.append(f"| {view} | {mask} | {NAMES[s]} | {ms([x['above_0.03mm2'] for x in d], 1)} | {ms([x['above_0.05mm2'] for x in d], 1)} | {ms([x['largest_mm2'] for x in d], 3)} | {ms([x['mean_of_the_ten_largest_mm2'] for x in d], 4)} |")
    lines.append("\n## Mean area and width of a space by distance from the margin of the zone (after Krawitz and others 2018, ten frames averaged, slab to 15 um below the IPL: 5,879 um2 and 56.0 um at 100 um; then 3,460 / 43; 2,630 / 38; 2,360 / 38; 2,070 / 36; from 600 um on about 1,830 to 1,950 um2 and 35 um)\n")
    lines.append("| view | mask | state | 0-100 um: area um2 / width um | 100-200 | 200-300 | 300-400 | 400-500 | 600-1000 |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    krawitz = {}
    for view in ("slab15", "bed1"):
        for mask in ("picture", "graph"):
            for s in STATES:
                if not all(s in records[e]["views"][view] for e in eyes):
                    continue
                cells = []
                for ring in ("0-100um", "100-200um", "200-300um", "300-400um", "400-500um"):
                    got = [records[e]["views"][view][s][mask]["by_distance_from_the_margin (spaces, mean area um2, mean width um)"].get(ring) for e in eyes]
                    got = [g for g in got if g]
                    cells.append(f"{np.mean([g[1] for g in got]):,.0f} / {np.mean([g[2] for g in got]):.0f}" if got else "-")
                    krawitz.setdefault(f"{view}|{mask}|{s}", {})[ring] = [float(np.mean([g[1] for g in got])), float(np.mean([g[2] for g in got]))] if got else None
                far = [records[e]["views"][view][s][mask]["600_to_1000um"] for e in eyes]
                far = [g for g in far if g[1] is not None]
                cells.append(f"{np.mean([g[1] for g in far]):,.0f} / {np.mean([g[2] for g in far]):.0f}" if far else "-")
                lines.append(f"| {view} | {mask} | {NAMES[s]} | " + " | ".join(cells) + " |")
    out["by distance"] = krawitz
    # the rule of 2 SD, with the delivered networks of all eyes as the yardstick, per ring of 100 um
    tables = {e: np.load(J / "rec" / "holes" / f"e{e}.npz") for e in eyes}
    lines.append("\n## The rule of Krawitz and others on the networks: a space whose area AND width are 2 SD or more above the mean of its ring of 100 um (yardstick: the delivered networks of all the eyes pooled; the paper's controls: a median of 2.09 % within 300 um and 3.10 % within 1000 um of the ring's area)\n")
    lines.append("| view | mask | state | within 300 um: share of the area of the spaces in spaces over the rule, %, median (least to most) | such spaces per eye | within 1000 um: share % | such spaces per eye |")
    lines.append("|---|---|---|---|---|---|---|")
    rule = {}
    for view in ("slab15", "bed1"):
        for mask in ("picture", "graph"):
            ref_key = f"{view}|delivered|{mask}"
            if not all(f"{ref_key}|area" in tables[e].files for e in eyes):
                continue
            area = np.concatenate([tables[e][f"{ref_key}|area"] for e in eyes])
            minor = np.concatenate([tables[e][f"{ref_key}|minor"] for e in eyes])
            dist = np.concatenate([tables[e][f"{ref_key}|dist"] for e in eyes])
            ring = np.minimum((dist / 0.1).astype(int), 9)
            ref = {k: (area[ring == k].mean(), area[ring == k].std(), minor[ring == k].mean(), minor[ring == k].std()) for k in range(10) if (ring == k).sum() >= 10}
            for s in STATES:
                key = f"{view}|{s}|{mask}"
                if not all(f"{key}|area" in tables[e].files for e in eyes):
                    continue
                rows = {0.3: ([], []), 1.0: ([], [])}
                for e in eyes:
                    a, mi, di = tables[e][f"{key}|area"], tables[e][f"{key}|minor"], tables[e][f"{key}|dist"]
                    rk = np.minimum((di / 0.1).astype(int), 9)
                    over = np.zeros(len(a), bool)
                    for k, (ma, sa, mm_, sm) in ref.items():
                        m = rk == k
                        over[m] = (a[m] >= ma + 2 * sa) & (mi[m] >= mm_ + 2 * sm)
                    for limit in rows:
                        m = di < limit
                        rows[limit][0].append(100 * float(a[m & over].sum() / max(a[m].sum(), 1e-12)))
                        rows[limit][1].append(int((m & over).sum()))
                rule[key] = {str(limit): {"share_%: median, least, most": [float(np.median(v[0])), float(np.min(v[0])), float(np.max(v[0]))], "spaces: median, most": [float(np.median(v[1])), int(np.max(v[1]))]} for limit, v in rows.items()}
                lines.append(f"| {view} | {mask} | {NAMES[s]} | {np.median(rows[0.3][0]):.2f} ({np.min(rows[0.3][0]):.2f} to {np.max(rows[0.3][0]):.2f}) | {np.median(rows[0.3][1]):.0f} ({np.max(rows[0.3][1])}) | "
                             f"{np.median(rows[1.0][0]):.2f} ({np.min(rows[1.0][0]):.2f} to {np.max(rows[1.0][0]):.2f}) | {np.median(rows[1.0][1]):.0f} ({np.max(rows[1.0][1])}) |")
    out["rule of 2 SD"] = rule
    lines.append("\n## The ten and the twenty largest spaces within 0.75 mm of the fovea, all beds in one projection (after Schottenhamml and others 2016, pictures of 5 eyes: 0.027 mm2 (SD 0.007) and 0.019 mm2 (SD 0.005))\n")
    lines.append("| view | mask | state | mean of the ten largest mm2 | of the twenty largest mm2 | the largest mm2 |")
    lines.append("|---|---|---|---|---|---|")
    for view in ("all", "slab15", "slab", "bed1"):
        for mask in ("picture", "graph"):
            for s in STATES:
                if not all(s in records[e]["views"][view] for e in eyes):
                    continue
                d = [records[e]["views"][view][s][mask]["within_0.75mm"] for e in eyes]
                out.setdefault("ten largest", {})[f"{view}|{mask}|{s}"] = [float(np.mean([x["mean_of_the_ten_largest_mm2"] for x in d])), float(np.mean([x["mean_of_the_twenty_largest_mm2"] for x in d]))]
                lines.append(f"| {view} | {mask} | {NAMES[s]} | {ms([x['mean_of_the_ten_largest_mm2'] for x in d], 4)} | {ms([x['mean_of_the_twenty_largest_mm2'] for x in d], 4)} | {ms([x['largest_mm2'] for x in d], 4)} |")
    (J / "work" / "holes_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    (J / "work" / "holes_tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
