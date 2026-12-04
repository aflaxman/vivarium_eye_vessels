"""The records of the queues C1, C2 and C3 (rules, break tests, spot checks) as tables: work/c_tables.md, work/c_summary.json.
python jd_csum.py"""
from __future__ import annotations

import json
from pathlib import Path

J = Path(__file__).resolve().parents[1]
REC = J / "rec"


def read(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def same_line(name: str) -> dict | None:
    out = {}
    for region in ("saved", "field"):
        r = read(REC / "same" / f"{name}_{region}.json")
        if r is None:
            continue
        ways = [r["a_in_b"], r["b_in_a"]]
        beds: dict = {}
        for w in ways:
            for k, x in w.get("by_bed (pieces that are not drawn)", {}).items():
                if x["without"] or x["another_lumen"]:
                    c = beds.setdefault(k, [0, 0])
                    c[0] += x["without"]; c[1] += x["another_lumen"]
        inside = [w.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") for w in ways]
        lum = [w.get("pieces_with_another_lumen: um inside the edge (least, median, most)") for w in ways]
        out[region] = {"pieces": [w.get("pieces", 0) for w in ways], "without": [w.get("without_the_same_piece", 0) for w in ways], "other_lumen": [w.get("with_another_lumen", 0) for w in ways],
                       "other_label": [w.get("with_another_kind_bed_or_role", 0) for w in ways], "by_bed (without, other lumen)": beds, "farthest_inside_um": max([i[3] for i in inside if i] + [x[2] for x in lum if x], default=None),
                       "largest_lumen_difference_um": max([w.get("largest_difference_of_lumen_um") or 0 for w in ways])}
    return out or None


def build_line(name: str) -> dict | None:
    b = read(REC / "build" / f"{name}.json")
    if b is None:
        return None
    o = b["own"]
    r = read(REC / "rows" / f"{name}.json")
    out = {"centre": b["centre"], "side": b["side"], "halo": b["halo"], "seconds": b["seconds_make"], "mb": b["peak_memory_mb_after_make"], "rows": b["segments"], "md5": b.get("md5"), "hashseed": b.get("pythonhashseed"),
           "own_field": [o["field_proper"]["pieces_on_no_way"], round(o["field_proper"]["mm_on_no_way"], 3)], "own_saved": [o["what_is_saved"]["pieces_on_no_way"], round(o["what_is_saved"]["mm_on_no_way"], 3)],
           "own_built": [o["built_box"]["pieces_on_no_way"], round(o["built_box"]["mm_on_no_way"], 3)], "widest_built": o["widest_dead_part_in_the_built_box"], "parts_saved": o["dead_parts_with_a_piece_in_what_is_saved"][:4],
           "not_drawn_saved_mm": round(o["what_is_saved"]["length_not_drawn_mm"], 1), "record_left_saved": b["wiring"].get("left_standing_on_no_way_in_what_is_saved"), "record_left_built": b["wiring"].get("left_standing_on_no_way_in_the_built_box"),
           "share_taken_saved_%": round(100 * b["wiring"].get("share_of_the_length_not_drawn_in_what_is_saved", 0.0), 3), "check": b["wiring"].get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"),
           "tips": [b["wiring"].get("tips_bare"), b["wiring"].get("tips_left_bare")], "tips_saved_own": o["drawn_tips_with_nothing_at_them"]["what_is_saved"], "text": {k: v["pieces_decided_otherwise"] for k, v in b.get("text", {}).items()}}
    if r is not None:
        q = r["field proper"]
        out["B_field"] = {"on_no_way": [q["on_no_way"], round(q["on_no_way_mm"], 3)], "blind": q["blind_ends"], "islands": q["islands_certain"], "bare_tips": q["bare_tips_of_drawn_vessels"]}
    return out


def main() -> None:
    out: dict = {}
    lines = ["# The rule tests, the break tests and the spot checks (code/jd_csum.py)\n"]
    # ---- C1 (1): tables against each other
    lines.append("\n## The text against the code: tables held against each other (code/jd_cols.py)\n")
    lines.append("| comparison | nodes: md5 equal / every column equal (rows) | segments: md5 equal / every shared column equal (rows) / columns only in one | layer file equal |")
    lines.append("|---|---|---|---|")
    cols = {}
    for path in sorted((REC / "cols").glob("*.json")):
        r = read(path)
        cols[path.stem] = {"nodes_md5": r["md5_equal"]["_nodes.parquet"], "segments_md5": r["md5_equal"]["_segments.parquet"], "layers_md5": r["md5_equal"]["_layers.npz"], "nodes_equal": r["nodes"]["every_shared_column_equal"],
                           "segments_equal": r["segments"]["every_shared_column_equal"], "only": [r["segments"]["columns_only_in_a"], r["segments"]["columns_only_in_b"]], "rows": r["segments"]["rows"]}
        lines.append(f"| {path.stem} | {r['md5_equal']['_nodes.parquet']} / {r['nodes']['every_shared_column_equal']} ({r['nodes']['rows'][0]}) | {r['md5_equal']['_segments.parquet']} / {r['segments']['every_shared_column_equal']} ({r['segments']['rows'][0]}) / "
                     f"{r['segments']['columns_only_in_a'] + r['segments']['columns_only_in_b']} | {r['layers_equal']} |")
    out["tables"] = cols
    # ---- builds of C1 to C3
    groups = {"C1: copies and text": ("copy_", "textedge_", "textalone_", "p10_", "orderalone_", "probe05_", "switched_", "asis0_"), "C1: hash seeds": ("h1_", "h4242_"), "C1: halos": ("halo0.6_", "halo0.8_", "halo1.5_"),
              "C2: a patch at the edges": ("cutref_", "cut1.9_", "cut1.5_", "cut2.9_", "cut2.45_", "cut_"), "C2: the fovea at the edges": ("zref_", "z1.9_", "z2.9_", "z2.6_"), "C2: the edge of the tissue": ("edge_", "edgebefore_"),
              "C2: tiles of a 12 mm field": ("tile_",), "C3: without sleeves": ("nosleeve_",), "C3: spot checks on shaping eyes": ("spotbefore_", "spotafter_"), "C3: fields away from the macula": ("far_",)}
    builds = {p.stem: build_line(p.stem) for p in sorted((REC / "build").glob("*.json")) if not p.stem.startswith(("before_", "after_", "asis_", "bedfirst_", "diag_"))}
    out["builds"] = builds
    for title, prefixes in groups.items():
        mine = {k: v for k, v in builds.items() if k.startswith(prefixes)}
        if not mine:
            continue
        lines.append(f"\n## {title}\n")
        lines.append("| build | centre; side; halo | s; MB | my count: on no way in the field proper / in what is saved / in the built box (pieces; mm) | the widest dead part in the built box (mm across; mm; hangs on) | second judge's rows, field proper: on no way / blind / islands / bare tips | removal's record: left in what is saved; taken out of what is saved % | drawn tips bare then / left bare (built box); with nothing in what is saved | same tissue against its reference, what is saved: pieces / without / other lumen / by bed / farthest inside um |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for name, v in mine.items():
            s = same_line(name)
            w = v["widest_built"]
            bq = v.get("B_field")
            st = "-" if not s or "saved" not in s else f"{s['saved']['pieces']} / {s['saved']['without']} / {s['saved']['other_lumen']} / {s['saved']['by_bed (without, other lumen)']} / {s['saved']['farthest_inside_um']}"
            if s and "field" in s:
                st += f" ; FIELD PROPER: {s['field']['without']} / {s['field']['other_lumen']}"
            lines.append(f"| {name} | {v['centre']}; {v['side']}; {v['halo']} | {v['seconds']}; {v['mb']} | {v['own_field']} / {v['own_saved']} / {v['own_built']} | " + ("none" if not w else f"{w['across_mm']}; {w['mm']}; {w['hangs_on']}") + " | "
                         + ("-" if not bq else f"{bq['on_no_way']} / {bq['blind']} / {bq['islands']} / {bq['bare_tips']}") + f" | {v['record_left_saved']}; {v['share_taken_saved_%']} | {v['tips']}; {v['tips_saved_own']} | {st} |")
    # ---- same bytes
    lines.append("\n## The same bytes from fresh processes with other hash seeds\n")
    by_field: dict = {}
    for name, v in builds.items():
        for tag in ("h1_", "h4242_"):
            if name.startswith(tag):
                by_field.setdefault(name[len(tag):], {})[v["hashseed"]] = v["md5"]
    for field in sorted(by_field):
        phase = read(REC / "build" / f"after_{field}.json")
        if phase is not None:
            by_field[field][phase.get("pythonhashseed") or "not set (random)"] = phase.get("md5")
        seeds = sorted(by_field[field], key=str)
        same = all(by_field[field][s] == by_field[field][seeds[0]] for s in seeds)
        out.setdefault("bytes", {})[field] = {"hash seeds": seeds, "every file the same": bool(same)}
        lines.append(f"- {field}: hash seeds {seeds}: nodes, segments and layer file the same bytes: {same}")
    # ---- the check ladder of the halo 1.5 builds
    lines.append("\n## The removal alone on graphs cut inside a box built with a halo of 1.5 mm (pieces of what is saved decided otherwise; a cut of 0.5 mm is the default box)\n")
    for name, v in builds.items():
        if name.startswith("halo1.5_") and v["check"]:
            ladder = {k: [c["pieces"], round(c["mm"], 3), c.get("by_bed")] for k, c in v["check"].items()}
            out.setdefault("ladder", {})[name] = ladder
            lines.append(f"- {name}: " + "; ".join(f"cut {k} mm inside (a halo of {1.5 - float(k):.1f} mm left): {c[0]} pieces, {c[1]} mm {c[2] or ''}" for k, c in ladder.items()))
    lines.append("\n## Same tissue of the C queues (second judge's same_tissue.py)\n")
    lines.append("| pair | region | pieces (each way) | without the same piece | another lumen (largest um) | another label | by bed (without, other lumen) | farthest inside the edge um |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for path in sorted((REC / "same").glob("*_saved.json")):
        name = path.stem[: -len("_saved")]
        if name.startswith(("after_", "bedfirst_")):
            continue
        s = same_line(name)
        out.setdefault("same", {})[name] = s
        for region, x in s.items():
            lines.append(f"| {name} | {region} | {x['pieces']} | {x['without']} | {x['other_lumen']} ({x['largest_lumen_difference_um']}) | {x['other_label']} | {x['by_bed (without, other lumen)']} | {x['farthest_inside_um']} |")
    (J / "work" / "c_summary.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    (J / "work" / "c_tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
