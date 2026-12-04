"""The tables of check.md, written from the measurements in out/ so that no number is typed by hand.

    /opt/vev/bin/python -I -B 14_report_tables.py

Reads out/registration/*.json, policies.json, ring_cover.json, visibility.json, look.json, fairness.json,
format.json, fix_thin.json and writes out/report_tables.json: {name of the table: markdown text}.
15_write_report.py puts them into pilot/check.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import checklib as cl  # noqa: E402

ORDER = [f"{n}_{i}_{s}" for s in ("svc", "dvc") for i in ("physics", "export") for n in ("mesh", "units", "growth", "meshnotwigs", "trees")
         if not (n == "meshnotwigs" and i == "export")]


def load(name: str) -> dict:
    return json.loads((cl.OUT / name).read_text())


def m(entry: dict, key: str, digits: int = 2, what: str = "mean") -> str:
    return f"{entry[key][what]:.{digits}f}" if key in entry and what in entry[key] else "-"


def registration() -> str:
    lines = ["| set | label | pictures with a label | best whole-pixel place not (0, 0) | rows, px: odd / even seeds | columns, px: odd / even seeds | "
             "spread over pictures (half the 5-95 % range): rows / columns | 16-line bands a pixel or more off | pictures with such a band |", "|---|---|---|---|---|---|---|---|---|"]
    for name in ORDER:
        result = load(f"registration/{name}.json")
        for kind in cl.labels_of(name):
            rows = [r for r in result["rows"] if r["label"] == kind and not r.get("empty")]
            if not rows:
                lines.append(f"| `{name}` | {kind} | 0 (every label empty) | - | - | - | - | - | - |")
                continue

            def med(key: str, parity: int) -> float:
                return float(np.median([r[key] for r in rows if r["seed"] % 2 == parity and r[key] == r[key]]))

            def spread(key: str) -> float:
                v = [r[key] for r in rows if r[key] == r[key]]
                return float(np.percentile(v, 95) - np.percentile(v, 5)) / 2

            off = sum(1 for r in rows if (r["whole_best_rows"], r["whole_best_columns"]) != (0, 0))
            bands = sum(r["bands_of_rows"] + r["bands_of_columns"] for r in rows)
            bands_off = sum(r["bands_of_rows_off"] + r["bands_of_columns_off"] for r in rows)
            pictures = sum(1 for r in rows if r["bands_of_rows_off"] + r["bands_of_columns_off"] > 0)
            sparse = kind in ("large", "thick")
            lines.append(f"| `{name}` | {kind} | {len(rows)} | {off} | {med('fine_rows', 1):+.2f} / {med('fine_rows', 0):+.2f} | {med('fine_columns', 1):+.2f} / {med('fine_columns', 0):+.2f} | "
                         f"{spread('fine_rows'):.2f} / {spread('fine_columns'):.2f} | " + ("(not reliable for a sparse label)" if sparse else f"{100 * bands_off / bands:.1f} %") +
                         f" | {'-' if sparse else pictures} |")
    return "\n".join(lines)


def policies() -> dict[str, str]:
    p, ring = load("policies.json"), load("ring_cover.json")
    out = {}
    real_all, real_large, real_thick = p["real"]["giarratano all (train, 21 regions of 91 px)"], p["real"]["octa500 large (train, 140 eyes)"], p["real"]["rose1_svc thick (train, 25)"]
    real_thin, real_union, real_deep = p["real"]["rose1_svc thin (train, 25)"], p["real"]["rose1_svc thick or thin (train, 25)"], p["real"]["rose1_dvc thin (train, 25)"]

    def mask_cell(e: dict) -> str:
        return f"{m(e, 'fraction', 3)}; {m(e, 'skeleton_mm_per_mm2', 1)}; {m(e, 'width_px')}; {m(e, 'opened3')}"

    lines = ["| set | `all`: fraction; skeleton mm/mm2; width px; area kept by a 3 x 3 opening | `large`: the same four | share of the `large` skeleton 1-2 / 3-4 / 5+ px wide | `thick`: the same four |",
             "|---|---|---|---|---|",
             f"| REAL, training parts | Giarratano: {mask_cell(real_all)} | OCTA-500: {mask_cell(real_large)} | {m(real_large, 'share_1_2px')} / {m(real_large, 'share_3_4px')} / {m(real_large, 'share_5px_up')} | "
             f"ROSE-1 `thick_gt`: {mask_cell(real_thick)} |"]
    for name in ORDER:
        if name.endswith("_svc"):
            e = p["sets"][name]
            lines.append(f"| `{name}` | {mask_cell(e['all'])} | {mask_cell(e['large'])} | {m(e['large'], 'share_1_2px')} / {m(e['large'], 'share_3_4px')} / {m(e['large'], 'share_5px_up')} | {mask_cell(e['thick'])} |")
    out["masks"] = "\n".join(lines)

    lines = ["| set | `thin`: pixel fraction | length, mm/mm2 | of it off the thick label | share of the line pixels on the thick label | capillary lines (off thick): pieces per mm2; median pixels of a piece; "
             "share in pieces under 10 px | pixels that thinning would still remove | thick or thin, fraction (what `rose1_svc` trains on) |", "|---|---|---|---|---|---|---|---|"]

    def thin_row(title: str, e: dict, u: dict) -> str:
        return (f"| {title} | {m(e, 'fraction', 4)} | {m(e, 'mm_per_mm2', 1)} | {m(e, 'mm_per_mm2_off_thick', 1)} | {m(e, 'share_of_pixels_on_thick')} | "
                f"{m(e, 'off_thick_pieces_per_mm2', 0)}; {m(e, 'off_thick_piece_pixels_median', 1)}; {m(e, 'off_thick_share_of_pixels_in_pieces_under_10px')} | {m(e, 'removed_by_thinning', 3)} | {m(u, 'fraction', 3)} |")

    lines.append(thin_row("REAL ROSE-1 `thin_gt`, `gt` (training part)", real_thin, real_union))
    for name in ORDER:
        if name.endswith("_svc"):
            lines.append(thin_row(f"`{name}`", p["sets"][name]["thin"], p["sets"][name]["thick or thin"]))
    out["lines"] = "\n".join(lines)

    lines = ["| set | lines, pixel fraction | grown by one pixel (what `rose1_dvc` trains on) | lines, mm per mm2 of picture | edge of the zone, um (sd between pictures) | reach beyond the edge: 50 / 90 / 95 % of the line pixels, um | "
             "lines per area of the ring, mm/mm2 | share of the ring that the grown label covers (smallest - largest picture) | median unmarked gap in the ring, px | centre of the ring from the middle of the picture, um | pictures with an empty label |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]

    def deep_row(title: str, e: dict, r: dict | None) -> str:
        edge = f"{e['edge_um']['mean']:.0f} ({e['edge_um']['sd']:.0f})" if "edge_um" in e else "-"
        cover = f"{r['cover']['mean']:.2f} ({r['cover']['min']:.2f} - {r['cover']['max']:.2f})" if r else "-"
        gap = f"{r['gap_pixels_median']['mean']:.1f}" if r else "-"
        empty = "-" if "empty" not in e else f"{int(round(e['empty']['mean'] * e['n']))} of {e['n']}"
        return (f"| {title} | {m(e, 'fraction', 4)} | {m(e, 'grown_fraction', 3)} | {m(e, 'mm_per_mm2')} | {edge} | {m(e, 'reach_p50_um', 0)} / {m(e, 'reach_p90_um', 0)} / {m(e, 'reach_p95_um', 0)} | "
                f"{m(e, 'mm_per_mm2_of_ring', 1)} | {cover} | {gap} | {m(e, 'centre_offset_um', 0)} | {empty} |")

    lines.append(deep_row("REAL ROSE-1 deep (training part)", real_deep, ring["ring"]["REAL rose1_dvc (train, 25)"]))
    for name in ORDER:
        if name.endswith("_dvc"):
            lines.append(deep_row(f"`{name}`", p["sets"][name]["thin"], ring["ring"].get(name)))
    out["deep"] = "\n".join(lines)
    return out


def visibility() -> dict[str, str]:
    v = load("visibility.json")
    zone = load("zone_contrast.json")["zone"]
    ident = load("deep_identity.json")
    same = load("same_acquisition.json")

    def dark(e: dict | None, counts: bool = False) -> str:
        if not e or e.get("n", 0) == 0:
            return "no label"
        d = e["dark_centre_line"]
        text = f"{d['mean']:.3f}"
        if counts:
            text += f" (worst {d['max']:.2f}; over 0.20 in {d['pictures_over_0p20']} of {e['n']}, over 0.30 in {d['pictures_over_0p30']})"
        return text

    def on_nothing(e: dict | None, real: dict) -> str:
        """The first reading of check.md, section 4.2: the share u of a centre line that lies where the
        picture shows nothing, if such a part is dark half of the time and the rest as often as the real
        label's centre line."""
        if not e or e.get("n", 0) == 0:
            return "-"
        d, d_real = e["dark_centre_line"]["mean"], real["dark_centre_line"]["mean"]
        return f"{max(0.0, (d - d_real) / (0.5 - d_real)):.2f}"

    r = v["real"]
    lines = ["| set | `all`: share of the centre line not above its surroundings | how far the centre line of `all` stands out, sd | first reading: share of `all` on nothing | "
             "probability that a pixel of `all` is brighter than one outside it | `large` | `thick` | `thin`, whole | `thin` off the thick label |", "|" + "---|" * 9]
    lines.append(f"| REAL, training parts | {dark(r['all'], True)} | {m(r['all'], 'contrast')} | 0 by definition | {m(r['all'], 'separability', 3)} | {dark(r['large'])} | {dark(r['thick'])} | {dark(r['thin'])} | "
                 f"{dark(r['thin off thick'])} |")
    for name in ORDER:
        if name.endswith("_svc"):
            e = v["sets"][name]
            lines.append(f"| `{name}` | {dark(e.get('all'), True)} | {m(e['all'], 'contrast')} | {on_nothing(e.get('all'), r['all'])} | {m(e['all'], 'separability', 3)} | {dark(e.get('large'))} | "
                         f"{dark(e.get('thick'))} | {dark(e.get('thin'))} | {dark(e.get('thin off thick'))} |")
    out = {"svc": "\n".join(lines)}

    lines = ["| set | deep `thin`: share of the centre line not above its surroundings | how far the centre line stands out, sd | first reading: share of the label on nothing | "
             "share of the picture away from the label that is brighter than the label's median | how much darker the zone is than its ring, sd: mean (smallest; pictures under 0.5) | "
             "picture brighter under the label than 3 px beside it, sd: own deep picture / superficial picture of the same name / deep picture of the next eye | own deep picture wins | "
             "superficial and deep picture paired by their scan lines (of 128; by chance 32) | deep pictures in which the wide superficial vessels are plain |", "|" + "---|" * 10]

    def zone_cell(z: dict | None) -> str:
        return "-" if not z else f"{z['mean']:.2f} ({z['min']:.2f}; {z['under_0p5']})"

    lines.append(f"| REAL ROSE-1 deep, training part | {dark(r['deep thin'], True)} | {m(r['deep thin'], 'contrast')} | 0 by definition | {m(r['deep thin'], 'bright_outside')} | "
                 f"{zone_cell(zone['REAL rose1_dvc (train, 25)'])} | not measured | | | not measured |")
    for name in ORDER:
        if name.endswith("_dvc"):
            e = v["sets"][name].get("deep thin")
            s = ident[name]["summary"]
            labelled = e and e.get("n", 0) > 0
            cells = (f"{s['on_own_deep']:+.2f} / {s['on_superficial']:+.2f} / {s['on_deep_of_next_eye']:+.2f}" if labelled else "no label")
            wins = f"{s['own_deep_beats_superficial']} and {s['own_deep_beats_next_eye']} of {s['with_label']}" if labelled else "-"
            lines.append(f"| `{name}` | {dark(e, True)} | {m(e, 'contrast') if labelled else '-'} | {on_nothing(e, r['deep thin'])} | {m(e, 'bright_outside') if labelled else '-'} | "
                         f"{zone_cell(zone.get(name))} | {cells} | {wins} | {same[name]['right']} | {s['replicas_plain']} |")
    out["dvc"] = "\n".join(lines)
    return out


def look() -> dict[str, str]:
    k = load("look.json")
    out = {}
    head = ("| pictures | mean grey | median | 99th percentile | pixels at 0 | grey levels | neighbour correlation of the fine grain | single hot pixels | bright area (Otsu) | "
            "scan lines that stand out: rows / columns per picture | grey in the zone over the 99th percentile | capillary lines over wide vessels | between vessels over wide vessels |")
    lines = [head, "|" + "---|" * 13]

    def row(title: str, e: dict) -> str:
        return (f"| {title} | {m(e, 'mean', 0)} | {m(e, 'p50', 0)} | {m(e, 'p99', 0)} | {m(e, 'zeros', 3)} | {m(e, 'levels', 0)} | {m(e, 'grain')} | {m(e, 'bright_dots', 4)} | {m(e, 'density_otsu')} | "
                f"{m(e, 'rows_standing_out', 1)} / {m(e, 'columns_standing_out', 1)} | {m(e, 'zone_grey_over_p99', 3)} | {m(e, 'capillary_over_wide')} | {m(e, 'between_over_wide')} |")

    for n in ("REAL giarratano (train, 21 regions)", "REAL rose1_svc (train, 25)", "REAL octa500 (train, 140; ILM-OPL)"):
        lines.append(row(n, k["real"][n]))
    for name in ORDER:
        if name.endswith("_svc"):
            lines.append(row(f"`{name}`", k["sets"][name]))
    out["svc"] = "\n".join(lines)

    lines = ["| pictures | mean grey | sd of grey | 99th percentile | pixels at 0 | neighbour correlation of the fine grain | single hot pixels | bright area (Otsu) | grey in the zone over the 99th percentile | "
             "grey on the labelled lines over the 99th percentile |", "|" + "---|" * 10]

    def drow(title: str, e: dict) -> str:
        return (f"| {title} | {m(e, 'mean', 0)} | {m(e, 'sd', 0)} | {m(e, 'p99', 0)} | {m(e, 'zeros', 3)} | {m(e, 'grain')} | {m(e, 'bright_dots', 4)} | {m(e, 'density_otsu')} | {m(e, 'zone_grey_over_p99', 3)} | "
                f"{m(e, 'deep_line_over_p99')} |")

    lines.append(drow("REAL rose1_dvc (train, 25)", k["real"]["REAL rose1_dvc (train, 25)"]))
    for name in ORDER:
        if name.endswith("_dvc"):
            lines.append(drow(f"`{name}`", k["sets"][name]))
    out["dvc"] = "\n".join(lines)

    lines = ["| pictures | mean grey: sd between pictures (between eyes / within an eye) | bright area (Otsu): the same | radius of the dark zone found in the picture, um: mean; sd (between eyes / within an eye) | "
             "its distance from the middle of the picture, um: mean (sd) |", "|---|---|---|---|---|"]

    def vrow(title: str, e: dict) -> str:
        def s(key: str, d: int) -> str:
            if key not in e:
                return "-"
            if "sd_between_eyes" in e[key]:
                return f"{e[key]['sd']:.{d}f} ({e[key]['sd_between_eyes']:.{d}f} / {e[key]['sd_within_eye']:.{d}f})"
            return f"{e[key]['sd']:.{d}f}"
        zone = f"{m(e, 'zone_radius_um', 0)}; {s('zone_radius_um', 0)}" if "zone_radius_um" in e else "-"
        offset = f"{m(e, 'zone_offset_um', 0)} ({m(e, 'zone_offset_um', 0, 'sd')})" if "zone_offset_um" in e else "-"
        return f"| {title} | {s('mean', 1)} | {s('density_otsu', 3)} | {zone} | {offset} |"

    for n in ("REAL giarratano (train, 21 regions)", "REAL rose1_svc (train, 25)", "REAL octa500 (train, 140; ILM-OPL)", "REAL rose1_dvc (train, 25)"):
        lines.append(vrow(n, k["real"][n]))
    for name in ORDER:
        lines.append(vrow(f"`{name}`", k["sets"][name]))
    out["variety"] = "\n".join(lines)
    return out


def format_table() -> str:
    f = load("format.json")
    lines = ["| set | pictures | files | MB | labels | split train / validation | validation eyes | eyes on both sides | distinct pictures | pictures of fewest / most grey levels | empty labels | problems |",
             "|" + "---|" * 12]
    for name in ORDER:
        r = f["sets"][name]
        g = r["grey_levels_per_picture"]
        lines.append(f"| `{name}` | {r['images']} | {r['files']} | {r['bytes'] / 1e6:.1f} | {', '.join(r['label_folders'])} | {r['split']['train']} / {r['split']['val']} | "
                     f"{', '.join(map(str, r['split']['eyes_val']))} | {len(r['split']['eyes_on_both_sides'])} | {r['distinct_pictures']} | {g['min']} / {g['max']} | "
                     f"{', '.join(f'{k}: {v}' for k, v in r['empty_labels'].items()) or 'none'} | {'; '.join(r['problems']) or 'none'} |")
    lines.append(f"\nAll 18 sets: {f['total_files']} files, {f['total_bytes'] / 1e6:.1f} MB.")
    return "\n".join(lines)


def fix_table() -> str:
    f = load("fix_thin.json")
    lines = ["| set | files of `labels/thin` changed | line pixels before | after | removed | pixels added | connected pieces before / after |", "|---|---|---|---|---|---|---|"]
    for name in ORDER:
        r = f[name]
        lines.append(f"| `{name}` | {r['files_changed']} of {r['files']} | {r['pixels_before']} | {r['pixels_after']} | {100 * r['removed_share']:.1f} % | {r['pixels_added']} | {r['pieces_before']} / {r['pieces_after']} |")
    return "\n".join(lines)


def main() -> None:
    tables = {"registration": registration(), "format": format_table(), "fix": fix_table()}
    tables.update({f"visibility_{k}": v for k, v in visibility().items()})
    tables.update({f"policies_{k}": v for k, v in policies().items()})
    tables.update({f"look_{k}": v for k, v in look().items()})
    cl.write_json(cl.OUT / "report_tables.json", tables)
    for name, text in tables.items():
        print(f"\n### {name}\n{text}")


if __name__ == "__main__":
    main()
