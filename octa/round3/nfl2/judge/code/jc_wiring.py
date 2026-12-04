"""Collect the three wiring counts of every field measured: judge B's rows on the field proper (work/w), the same over what
is saved less a rim of 50 um (work/saved_wiring) and my own count (work/own).   python jc_wiring.py OUT.json [--md]"""
import json
import sys
from pathlib import Path

J = Path(__file__).resolve().parent.parent
W = J / "work"
NFB = "nerve fibre layer"


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def main() -> None:
    out = {}
    names = sorted({p.stem for p in (W / "w").glob("*.json")} | {p.stem for p in (W / "own").glob("*.json")})
    for name in names:
        w, s, o = load(W / "w" / f"{name}.json"), load(W / "saved_wiring" / f"{name}.json"), load(W / "own" / f"{name}.json")
        row: dict = {}
        if w:
            e, b = w["ends_and_islands"], w["both_sides"]
            parts = b["parts_of_the_graph_of_vessels_not_drawn"]
            pairs = w["crossings_without_a_junction"]["pairs"]
            row["B field proper"] = dict(
                blind_ends=e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], islands=e["islands (parts without a drawn vessel)"]["certain (no cut end)"],
                island_mm_in_field=e["islands (parts without a drawn vessel)"]["length_mm_certain_in_the_field_proper"],
                bare_tips=e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"], stub_mm=e.get("drawn_vessel_beyond_its_last_junction_mm (sum over those tips)"),
                longest_stub_um=e.get("longest_such_stub_um"),
                on_no_way=b["on_no_way_from_an_artery_to_a_vein"], on_no_way_mm=b["their_length_mm"], by_bed_mm={k: v for k, v in b["by_bed_mm"].items() if v},
                one_sided=sum(parts[k]["parts"] for k in ("arteries only, certain", "veins only, certain", "neither, certain")),
                crossings_at_one_depth_with_the_bed={k: v["at_one_depth"] for k, v in pairs.items() if "nerve fibre bed" in k and v["at_one_depth"]},
            )
        if s:
            for key, short in (("what is saved", "B all saved"), ("what is saved less a rim of 50 um", "B saved less rim")):
                e, b = s[key]["ends_and_islands"], s[key]["both_sides"]
                row[short] = dict(blind_ends=e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], islands=e["islands (parts without a drawn vessel)"]["certain (no cut end)"],
                                  on_no_way=b["on_no_way_from_an_artery_to_a_vein"], on_no_way_mm=b["their_length_mm"], by_bed_mm={k: v for k, v in b["by_bed_mm"].items() if v},
                                  examples=b.get("examples_xy_mm_bed_um", [])[:4])
        if o:
            c = o["on no way, certain (a cut end counts as an artery and a vein)"]
            st = o["on no way, strict (a cut end counts as nothing)"]
            k = o["on no way, when a way may not pass a node of a drawn vessel"]
            row["mine"] = dict(
                blind_ends_field=o["ends"]["field proper"]["blind_ends"], blind_ends_saved_less_rim=o["ends"]["saved less a rim of 50 um"]["blind_ends"],
                bare_tips_field=o["ends"]["field proper"]["bare_tips_of_drawn_vessels"],
                islands_certain=o["islands"]["certain"], islands_certain_in_field=o["islands"]["certain_in_the_field_proper"],
                one_sided={a: v["parts"] for a, v in o["one-sided parts without a cut end"].items()},
                field=dict(pieces=c["field proper"]["pieces"], mm=c["field proper"]["mm"], by_bed_mm=c["field proper"]["by_bed_mm"], bed0=c["field proper"]["of_the_nerve_fibre_bed_and_its_links_and_ties"]),
                saved_less_rim=dict(pieces=c["saved less a rim of 50 um"]["pieces"], mm=c["saved less a rim of 50 um"]["mm"], by_bed_mm=c["saved less a rim of 50 um"]["by_bed_mm"],
                                    bed0=c["saved less a rim of 50 um"]["of_the_nerve_fibre_bed_and_its_links_and_ties"], examples=c["saved less a rim of 50 um"]["examples_xy"]),
                strict_field=dict(pieces=st["field proper"]["pieces"], mm=st["field proper"]["mm"], by_bed_mm=st["field proper"]["by_bed_mm"]),
                no_drawn_node_inside_field=dict(pieces=k["field proper"]["pieces"], mm=k["field proper"]["mm"], by_bed_mm=k["field proper"]["by_bed_mm"]),
                pieces=o["network"]["pieces"])
        out[name] = row
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    if "--md" in sys.argv:
        print("| field | B: blind ends; islands; on no way (mm; by bed); one-sided | B, saved less 50 um: on no way (mm; by bed) | mine: blind ends; islands; on no way pieces (mm; by bed) field proper | mine, saved less 50 um | mine: bed 0 and its links on no way, field / saved less rim (pieces) | bare tips (B) |")
        print("|---|---|---|---|---|---|---|")
        for name, r in out.items():
            b, sr, m = r.get("B field proper"), r.get("B saved less rim"), r.get("mine")
            f = lambda d: ", ".join(f"{k} {v:.3f}" for k, v in d.items()) if d else "-"
            print("|", name, "|", f"{b['blind_ends']}; {b['islands']}; {b['on_no_way']} ({b['on_no_way_mm']:.3f}; {f(b['by_bed_mm'])}); {b['one_sided']}" if b else "-", "|",
                  f"{sr['on_no_way']} ({sr['on_no_way_mm']:.3f}; {f(sr['by_bed_mm'])})" if sr else "-", "|",
                  f"{m['blind_ends_field']}; {m['islands_certain_in_field']}; {m['field']['pieces']} ({m['field']['mm']:.3f}; {f(m['field']['by_bed_mm'])})" if m else "-", "|",
                  f"{m['saved_less_rim']['pieces']} ({m['saved_less_rim']['mm']:.3f}; {f(m['saved_less_rim']['by_bed_mm'])})" if m else "-", "|",
                  f"{m['field']['bed0']['bed_pieces']}+{m['field']['bed0']['link_pieces']} / {m['saved_less_rim']['bed0']['bed_pieces']}+{m['saved_less_rim']['bed0']['link_pieces']}" if m else "-", "|",
                  b["bare_tips"] if b else "-", "|")


if __name__ == "__main__":
    main()
