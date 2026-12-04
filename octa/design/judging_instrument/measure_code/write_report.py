"""measure.md from its parts: the hand-written texts in work/report/ and the tables made by
tables.py, darkness.py, bench_summary.py.

    python -I write_report.py

Parts are joined in the order of their file names. Parts that this script writes itself:
20_tables.md (from work/tables/main.md), 31_network_instrument_table.md, 81_claims_table.md.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
PARTS = WORK / "report"
TABLES = WORK / "tables"
DEVICE_NAMES = {
    "angiovue_3mm": "AngioVue 3 mm", "angiovue_6mm_hd": "AngioVue HD 6 mm", "triton_3mm": "Triton 3 mm", "triton_6mm": "Triton 6 mm",
    "plex_3mm": "PLEX Elite 3 mm", "plex_6mm": "PLEX Elite 6 mm", "angiovue_regions": "AngioVue 3 mm, Edinburgh cut-outs",
}  # fmt: skip
SLAB_NAMES = {"superficial": "superficial", "deep": "deep", "deep_raw": "deep, no removal", "all": "both complexes", "retina": "whole retina", "superficial_region": "superficial cut-outs"}


def f(value, digits: int) -> str:
    return "-" if value is None or value != value else f"{value:.{digits}f}"


def network_instrument_table() -> str:
    data = json.loads((TABLES / "network_against_instrument.json").read_text())
    digits = {"density": 3, "skeleton_mm_per_mm2": 1, "gap_distance_mean_um": 1, "zone_area_mm2": 3, "ridge_mm_per_mm2": 1, "grey_p50_rel": 3, "ridge_brightness_rel": 3}
    names = {"density": "vessel density", "skeleton_mm_per_mm2": "skeleton length (mm/mm2)", "gap_distance_mean_um": "distance to the nearest vessel (um)", "zone_area_mm2": "area of the avascular zone (mm2)"}
    lines = [
        "| device, slab | quantity | real: median (SD between pictures), n | thin volume: mesh / units / growth | export: mesh / units / growth | moved by the instrument (real SDs) | moved by the network (real SDs) | moves more |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for device, slabs in data.items():
        for slab, rows in slabs.items():
            if slab == "superficial_region":
                continue
            for key, name in names.items():
                if key not in rows:
                    continue
                r = rows[key]
                d = digits[key]
                lines.append(
                    f"| {DEVICE_NAMES[device]}, {SLAB_NAMES[slab]} | {name} | {f(r['real_median'], d)} ({f(r['real_sd'], d)}), {r['real_n']} | "
                    + " / ".join(f(r["physics"][x], d) for x in ("mesh", "units", "growth")) + " | " + " / ".join(f(r["export"][x], d) for x in ("mesh", "units", "growth"))
                    + f" | {f(r['moved_by_instrument_in_real_sd'], 1)} | {f(r['moved_by_network_in_real_sd'], 1)} | {r['moves_more']} |"
                )  # fmt: skip
    return "\n".join(lines) + "\n"


def slab_relation_table() -> str:
    """Item 5 in one table: the deep slab against the superficial one, real and rendered, with the
    device's removal of projections and without it."""
    import sys

    sys.path.insert(0, str(HERE))
    import tables as tb

    lines = [
        "| device | deep slab | quantity | real: median (quartiles), n | thin volume: designs; stand-in | export: designs; stand-in |",
        "|---|---|---|---|---|---|",
    ]
    rendered = {proto: [r for r in tb.load(tb.MEASURED / f"nominal__{proto}.jsonl") if r.get("variant") == "asis"] for proto in ("physics", "export")}
    for device in ("angiovue_3mm", "angiovue_6mm_hd", "triton_3mm", "triton_6mm", "plex_3mm", "plex_6mm"):
        real_all = tb.real_rows(device)
        for slab, label in (("deep", "with removal of projections"), ("deep_raw", "without removal")):
            for key, name, digits in (("pair_correlation", "correlation with the superficial slab", 3), ("pair_copy_of_wide_vessels", "copy of wide superficial vessels / their contrast", 3)):
                real = tb.summary([r for r in real_all if r["slab"] == slab], key)
                cells = []
                for proto in ("physics", "export"):
                    rows = [r for r in rendered[proto] if r["device"] == device and r["slab"] == slab]
                    designs = [tb.centre(tb.values([r for r in rows if r["design"] == d], key), key) for d in tb.DESIGNS]
                    designs = [v for v in designs if v == v]
                    standin = tb.centre(tb.values([r for r in rows if r["design"] == "standin"], key), key)
                    cells.append("-" if not designs else f"{f(sorted(designs)[len(designs) // 2], digits)} [{', '.join(f(v, digits) for v in designs)}]; {f(standin, digits)}")
                real_text = "no real pictures of this kind" if real.get("n", 0) == 0 else f"{f(real['median'], digits)} ({f(real['q25'], digits)} to {f(real['q75'], digits)}), {real['n']}"
                if cells == ["-", "-"] and real.get("n", 0) == 0:
                    continue
                lines.append(f"| {DEVICE_NAMES[device]} | {label} | {name} | {real_text} | {cells[0]} | {cells[1]} |")
    return "\n".join(lines) + "\n"


def median_table() -> str:
    """Median grey level of the superficial slab: real, and both prototypes on stand-in and designs."""
    tables = json.loads((TABLES / "main.json").read_text())
    names = {"angiovue_3mm": "AngioVue 3 mm (ROSE-1)", "angiovue_regions": "AngioVue 3 mm, cut-outs (Edinburgh)", "triton_3mm": "Triton 3 mm (OCTAGON)", "plex_3mm": "PLEX Elite 3 mm (AROMA)",
             "angiovue_6mm_hd": "AngioVue HD 6 mm (Edmond)", "triton_6mm": "Triton 6 mm (OCTAGON)", "plex_6mm": "PLEX Elite 6 mm (AROMA)"}  # fmt: skip
    lines = ["| device (real set) | real: median (quartiles) | thin volume: stand-in | thin volume: mesh / units / growth | export: stand-in | export: mesh / units / growth |", "|---|---|---|---|---|---|"]
    for device, name in names.items():
        if device not in tables or "superficial" not in tables[device]["slabs"]:
            continue
        row = {r["key"]: r for r in tables[device]["slabs"]["superficial"]["rows"]}["grey_p50"]
        real = row["real"]
        cells = []
        for proto in ("physics", "export"):
            fam = row[proto]["by_family"]
            cells.append(f(fam["standin"]["value"], 0))
            cells.append(" / ".join(f(fam[x]["value"], 0) for x in ("mesh", "units", "growth")))
        lines.append(f"| {name} | {f(real['median'], 0)} ({f(real['q25'], 0)} to {f(real['q75'], 0)}) | " + " | ".join(cells) + " |")
    return "\n".join(lines)


INSITU_NAMES = {"physics": "thin volume", "export": "export"}


def insitu_tables() -> dict:
    """Tables from work/insitu.json: Mo's study inside rendered eyes, ridges by true lumen, ridges by speed."""
    path = WORK / "insitu.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    mo = [
        "| prototype | preset, slab | vessels | their lumens: mean (SD), um | apparent width: mean (SD), smallest, um | widening: mean (SD), um | slope, um per um | weighted to Mo's lumens: widening mean (SD), slope |",
        "|---|---|---|---|---|---|---|---|",
        "| published (Mo 2016) | AngioVue 3 mm, both complexes | 273 | 14.2 (6.3) | 19.9 (5.9), 11 | 5.7 (3.2) | none found | |",
    ]
    for key, entry in data.items():
        parts = key.split("/")
        if len(parts) != 4 or parts[3] != "all designs" or "as_mo_2016" not in entry:
            continue
        proto, preset, slab = parts[:3]
        m = entry["as_mo_2016"]
        w = entry.get("as_mo_2016_with_mo_lumens")
        tail = "-" if w is None else f"{f(w['widening_mean_um'], 1)} ({f(w['widening_sd_um'], 1)}), {f(w['widening_slope_um_per_um'], 2)}"
        mo.append(f"| {INSITU_NAMES[proto]} | {DEVICE_NAMES[preset]}, {SLAB_NAMES[slab]} | {m['n']} | {f(m['lumen_mean_um'], 1)} ({f(m['lumen_sd_um'], 1)}) | {f(m['apparent_mean_um'], 1)} ({f(m['apparent_sd_um'], 1)}), {f(m['apparent_min_um'], 1)} | {f(m['widening_mean_um'], 1)} ({f(m['widening_sd_um'], 1)}) | {f(m['widening_slope_um_per_um'], 2)} | {tail} |")
    lumen = ["| true lumen of the vessel under the ridge, um | thin volume: ridges | brightness / V: median (10th to 90th percentile) | width by Mo's rule, um | export: ridges | brightness / V: median (10th to 90th percentile) | width by Mo's rule, um |", "|---|---|---|---|---|---|---|"]
    both = {proto: {(b["lumen_from_um"], b["lumen_to_um"]): b for b in data.get(f"{proto}/angiovue_3mm/superficial/all designs", {}).get("by_lumen", [])} for proto in ("physics", "export")}
    for bounds in sorted(set(both["physics"]) | set(both["export"])):
        cells = []
        for proto in ("physics", "export"):
            b = both[proto].get(bounds)
            cells += ["-", "-", "-"] if b is None else [str(b["n"]), f"{f(b['brightness_rel_median'], 2)} ({f(b['brightness_rel_p10'], 2)} to {f(b['brightness_rel_p90'], 2)})", f(b["mo_width_median_um"], 1)]
        label = f"{bounds[0]:g} to {bounds[1]:g}" if bounds[1] < 100 else f"{bounds[0]:g} and more"
        lumen.append(f"| {label} | " + " | ".join(cells) + " |")
    speed = ["| speed of the blood under the ridge, mm/s | " + " | ".join(f"{INSITU_NAMES[p]}, {DEVICE_NAMES[d]}: ridges, brightness / V" for p in ("physics", "export") for d in ("angiovue_3mm", "triton_3mm", "plex_3mm")) + " |", "|---|" + "---|" * 6]
    tables = {(p, d): {(b["speed_from_mm_s"], b["speed_to_mm_s"]): b for b in data.get(f"{p}/{d}/superficial/all designs", {}).get("capillary_ridges_by_speed", [])} for p in ("physics", "export") for d in ("angiovue_3mm", "triton_3mm", "plex_3mm")}
    for bounds in sorted(set().union(*[set(v) for v in tables.values()])):
        cells = []
        for key in tables:
            b = tables[key].get(bounds)
            cells.append("-" if b is None else f"{b['n']}, {f(b['brightness_rel_median'], 2)}")
        label = f"{bounds[0]:g} to {bounds[1]:g}" if bounds[1] < 5 else f"{bounds[0]:g} and more"
        speed.append(f"| {label} | " + " | ".join(cells) + " |")
    shares = []
    for (p, d) in tables:
        v = data.get(f"{p}/{d}/superficial/all designs", {}).get("capillary_ridges_share_slower_than_0p05_mm_s")
        shares.append("-" if v is None else f(100.0 * v, 1) + " %")
    speed.append("| share of the capillary ridges found that lie on capillaries slower than 0.05 mm/s | " + " | ".join(shares) + " |")
    return {"@INSITU_MO_TABLE@": "\n".join(mo), "@INSITU_LUMEN_TABLE@": "\n".join(lumen), "@INSITU_SPEED_TABLE@": "\n".join(speed)}


def lines_tables() -> dict:
    """Rates of line events (all nominal pictures of a prototype, stand-ins included) and the
    validation of the detector (work/lines_validation.json)."""
    import sys

    sys.path.insert(0, str(HERE))
    import numpy as np

    import tables as tb

    out = {}
    rendered = {proto: [r for r in tb.load(tb.MEASURED / f"nominal__{proto}.jsonl") if r.get("variant") == "asis" and r["slab"] == "superficial"] for proto in ("physics", "export")}
    lines = ["| device | along | real: events per picture (standard error), pictures | runs of bright lines / of dark lines / lone breaks | thin volume: events (SE), pictures | bright / dark / breaks | export: events (SE), pictures | bright / dark / breaks |", "|---|---|---|---|---|---|---|---|"]

    def cell(rows: list[dict], axis: str) -> tuple[str, str]:
        v = tb.values(rows, f"lines_{axis}_events")
        if v.size == 0:
            return "-", "-"
        parts = " / ".join(f(float(tb.values(rows, f"lines_{axis}_{k}").mean()), 2) for k in ("bright", "dark", "breaks"))
        return f"{f(float(v.mean()), 2)} ({f(float(np.sqrt(max(v.mean(), 1.0 / v.size) / v.size)), 2)}), {v.size}", parts

    for device in ("angiovue_3mm", "angiovue_6mm_hd", "triton_3mm", "triton_6mm", "plex_3mm", "plex_6mm"):
        real = [r for r in tb.real_rows(device) if r["slab"] == "superficial"]
        if not real:
            continue
        for axis, name in (("rows", "rows"), ("cols", "columns")):
            cells = []
            for rows in (real, [r for r in rendered["physics"] if r["device"] == device], [r for r in rendered["export"] if r["device"] == device]):
                cells += list(cell(rows, axis))
            lines.append(f"| {DEVICE_NAMES[device]} | {name} | " + " | ".join(cells) + " |")
    out["@LINES_RATE_TABLE@"] = "\n".join(lines)
    path = WORK / "lines_validation.json"
    if path.exists():
        data = json.loads(path.read_text())
        mine = ["| prototype, preset | pictures without motion | false alarms per picture: rows / columns | bright lines found, by share of the way to the plateau: 0.03 / 0.05 / 0.1 / 0.2 / 0.4 | breaks found, by shift: 1 / 2 / 3 px |", "|---|---|---|---|---|"]
        for proto, by_device in data["planted_by_me"].items():
            for device, r in by_device.items():
                bright = " / ".join(f(v, 2) for v in r["bright_lines_found_by_share"].values())
                breaks = " / ".join(f(v, 2) for v in r["breaks_found_by_shift_px"].values())
                mine.append(f"| {INSITU_NAMES[proto]}, {DEVICE_NAMES[device]} | {r['pictures_without_motion']} | {f(r['false_alarms_per_picture_rows'], 2)} / {f(r['false_alarms_per_picture_cols'], 2)} | {bright} | {breaks} |")
        out["@LINES_MINE_TABLE@"] = "\n".join(mine)
        theirs = ["| prototype, preset | pictures | events planted per picture | found, by kind of event (found / planted) | detections where nothing was planted, per picture |", "|---|---|---|---|---|"]
        for proto, by_device in data["planted_by_the_prototypes"].items():
            for device, r in by_device.items():
                kinds = "; ".join(f"{k}: {v['found']} / {v['planted']}" for k, v in r["found_by_kind"].items())
                theirs.append(f"| {INSITU_NAMES[proto]}, {DEVICE_NAMES[device]} | {r['pictures']} | {f(r['planted_events_per_picture'], 2)} | {kinds} | {f(r['detected_lines_without_a_planted_event_per_picture'], 2)} |")
        out["@LINES_THEIRS_TABLE@"] = "\n".join(theirs)
    return out


def claims_table() -> str:
    path = WORK / "claims.json"
    if not path.exists():
        return ""
    claims = json.loads(path.read_text())
    lines = ["| # | designer | claim | what I measured | verdict |", "|---|---|---|---|---|"]
    for i, c in enumerate(claims, start=1):
        lines.append(f"| {i} | {c['designer']} | {c['claim']} | {c['measured']} | {c['verdict']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    PARTS.mkdir(parents=True, exist_ok=True)
    if (TABLES / "main.md").exists():
        (PARTS / "20_tables.md").write_text("## 2. Real exports against both prototypes, device by device\n" + (TABLES / "main.md").read_text())
    if (TABLES / "network_against_instrument.json").exists():
        (PARTS / "31_network_instrument_table.md").write_text(network_instrument_table())
    (PARTS / "33_slab_relation_table.md").write_text(slab_relation_table())
    if (TABLES / "bench.md").exists():
        (PARTS / "51_bench_tables.md").write_text((TABLES / "bench.md").read_text())
    table = claims_table()
    if table:
        (PARTS / "81_claims_table.md").write_text(table)
    text = "\n".join(p.read_text().rstrip() + "\n" for p in sorted(PARTS.glob("*.md")))
    text = text.replace("@MEDIAN_TABLE@", median_table())
    for mark, table in {**insitu_tables(), **lines_tables()}.items():
        text = text.replace(mark, table)
    (ROOT / "measure.md").write_text(text)
    print("measure.md:", len(text.split()), "words,", len(text.splitlines()), "lines; parts:", [p.name for p in sorted(PARTS.glob("*.md"))])


if __name__ == "__main__":
    main()
