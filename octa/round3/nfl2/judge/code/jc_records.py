"""What the bed's own record says in the description of every network I built with the mended prototype (nets/nfl2/*.json): made
over asked, the share of the traced bed that lies on no ear and is not made, the longest witness length and the largest debt
of an ear, the build's own check of ways, and what "revive" did (pieces that the other beds' removal left standing on no way:
how many, how many the bed brought onto an ear, what still stands on no way in what is saved).
      python jc_records.py OUT.json"""
import json, re, sys
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
rows = {}
for p in sorted((J / "nets" / "nfl2").glob("*.json")):
    if p.name.endswith(".build.json"):
        continue
    try:
        d = json.loads(p.read_text())
    except Exception:
        continue
    n = (d.get("growth") or {}).get("nfl")
    if not n:
        continue
    e, c, h = n.get("ears", {}), n.get("check_of_ways", {}), n.get("nerve_head", {})
    st = n.get("length_in_what_is_saved_step_by_step", {})
    rows[p.stem] = dict(
        seed=d.get("seed"), side=(d.get("field") or {}).get("side"), made_over_asked=st.get("bed_made_over_asked"), asked_mm=st.get("asked_by_rule_2_2_mm"),
        traced_mm=st.get("capillaries_as_traced_where_the_sheet_is_mm"), clear_of_drawn_walls_mm=st.get("capillaries_clear_of_drawn_walls_mm"),
        on_no_ear_share=e.get("share_of_the_bed_on_no_ear_in_what_is_saved"), on_no_ear_on_the_head=(e.get("on_the_nerve_head") or {}).get("share_on_no_ear"),
        longest_witness_mm=e.get("longest_witness_mm"), largest_debt_mm=e.get("largest_debt_mm"), said_again=e.get("said_again"),
        check_bed_on_no_way=c.get("pieces_of_the_bed_on_no_way"), check_links_ties_on_no_way=c.get("pieces_of_links_and_ties_on_no_way"),
        left_standing_pieces=c.get("pieces_left_standing_by_the_other_beds"), left_standing_mm_built=c.get("their_length_in_the_built_box_mm"), left_standing_mm_saved=c.get("in_what_is_saved_mm"),
        revived_mm_built=c.get("of_these_on_a_way_now_mm"), revived_mm_saved=c.get("on_a_way_now_in_what_is_saved_mm"), revived_pieces=e.get("of_these_brought_onto_an_ear"),
        still_dead_saved_pieces=(c.get("still_on_no_way_in_what_is_saved") or {}).get("pieces"), still_dead_saved_mm=(c.get("still_on_no_way_in_what_is_saved") or {}).get("mm"),
        ties=h.get("ties"), ties_made=e.get("ties_made"), tips_left_bare_on_the_head=(n.get("tips") or {}).get("left_bare_on_the_nerve_head"),
        walls_share_of_traced=None if not st.get("capillaries_as_traced_where_the_sheet_is_mm") else 1 - st.get("capillaries_clear_of_drawn_walls_mm", 0) / st["capillaries_as_traced_where_the_sheet_is_mm"],
        seconds_nfl=n.get("seconds"), seconds=d.get("seconds"), peak_memory_mb=d.get("peak_memory_mb"))
def col(key, names):
    v = [rows[k][key] for k in names if rows[k].get(key) is not None]
    return None if not v else dict(n=len(v), mean=float(np.mean(v)), least=float(np.min(v)), most=float(np.max(v)))
kinds = {"3 mm at the fovea": r"^\d{4}_fovea3$", "6 mm at the fovea": r"^\d{4}_fovea6$", "4 mm about (0.5, 0)": r"^\d{4}_m4$", "disc fields": r"^\d{4}_disc45$", "every field built": r"."}
summary = {}
for kind, pat in kinds.items():
    names = [k for k in rows if re.search(pat, k)]
    summary[kind] = {"fields": len(names), **{key: col(key, names) for key in ("made_over_asked", "on_no_ear_share", "on_no_ear_on_the_head", "walls_share_of_traced", "longest_witness_mm", "largest_debt_mm", "said_again",
                                                                              "check_bed_on_no_way", "check_links_ties_on_no_way", "left_standing_pieces", "revived_pieces", "revived_mm_built", "revived_mm_saved", "still_dead_saved_mm")}}
    s = summary[kind]
    f = lambda c, dg=3: "-" if c is None else f"{c['mean']:.{dg}f} ({c['least']:.{dg}f} to {c['most']:.{dg}f}; n {c['n']})"
    print(f"{kind}: fields {len(names)} | made over asked {f(s['made_over_asked'])} | on no ear {f(s['on_no_ear_share'])} | walls take {f(s['walls_share_of_traced'])} | longest witness {f(s['longest_witness_mm'], 5)} | debt {f(s['largest_debt_mm'], 5)} | check: bed {f(s['check_bed_on_no_way'], 0)}, links/ties {f(s['check_links_ties_on_no_way'], 0)} | revived pieces {f(s['revived_pieces'], 1)}, mm in what is saved {f(s['revived_mm_saved'])} | still dead in what is saved mm {f(s['still_dead_saved_mm'])}")
big = sorted(((r["revived_mm_saved"] or 0, k) for k, r in rows.items()), reverse=True)[:8]
print("largest revived length in what is saved:", [(k, round(v, 3)) for v, k in big])
fields_with_revived = [k for k, r in rows.items() if (r["revived_mm_saved"] or 0) > 0]
print("fields with any revived piece in what is saved:", len(fields_with_revived), "of", len(rows))
Path(sys.argv[1]).write_text(json.dumps({"summary": summary, "fields_with_revived_in_what_is_saved": fields_with_revived, "rows": rows}, indent=1) + "\n")
