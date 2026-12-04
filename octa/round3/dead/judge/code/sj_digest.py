"""The second judge's digest: the numbers of the findings that the first judge's tables do not print as such, read
from work/summary.json (code/jd_sum.py) and from the records. Nothing is typed in.   python sj_digest.py > work/sj_digest.txt
"""
import collections
import glob
import json
import os
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
s = json.loads((J / "work" / "summary.json").read_text())
FIELDS = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head", "o3": "3 mm about (0.137, -0.291)"}


def stat(v, digits=3):
    v = [x for x in v if x is not None]
    if not v:
        return "-"
    return f"mean {np.mean(v):.{digits}f}, median {np.median(v):.{digits}f} ({min(v):.{digits}f} to {max(v):.{digits}f}; n {len(v)})"


print("# digest of the second judge (code/sj_digest.py)\n")
# ---- 1. the builds of the frozen copy as it is
n = 0; dead_built = []; left = []; peel = 0; rows_equal = 0
kinds = collections.Counter()
for p in sorted(glob.glob(str(J / "rec" / "build" / "*.json"))):
    r = json.load(open(p)); name = os.path.basename(p)[:-5]
    if r["proto"] != "proto_m" or r.get("params") is not None or r.get("probes"):
        continue
    n += 1; kinds[(r["side"], r["halo"])] += 1
    o = r["own"]
    if o["built_box"]["pieces_on_no_way"]:
        dead_built.append((name, r["centre"], o["built_box"]["pieces_on_no_way"], round(o["built_box"]["mm_on_no_way"], 3), o["what_is_saved"]["pieces_on_no_way"]))
    w = r["wiring"]
    ls = w.get("left_standing_on_no_way_in_what_is_saved") or {}
    lb = w.get("left_standing_on_no_way_in_the_built_box") or {}
    if ls.get("pieces") or lb.get("vessels"):
        left.append((name, ls.get("pieces"), lb))
    peel += int(o["links_taken_by_the_last_peel"] > 0)
    rows_equal += int(bool(o["pieces_in_what_is_saved_equal_the_rows_of_the_file"]))
print(f"1. builds of the frozen copy as it is (default parameters, no probe): {n}; by (side, halo): {dict(sorted(kinds.items()))}")
print(f"   with a piece on no way in the built box by the judge's count: {len(dead_built)}: {dead_built}")
print(f"   with something left standing by the removal's own record: {left}")
print(f"   builds in which the last peel takes a link: {peel}; pieces of what is saved equal the rows of the file in {rows_equal} of {n}")

# ---- 2. by field: eyes, fault, tips, share taken, cost
print("\n2. by field (from work/summary.json)")
for f, label in FIELDS.items():
    rows = [r for r in s["rows"] if r["field"] == f]
    both = [r for r in rows if "before" in r and "after" in r]
    aft = [r for r in rows if "after" in r]
    print(f"\n## {label}: rows {len(rows)}; with before and after {len(both)}; eyes {sorted(r['eye'] for r in aft)}")
    for state in ("before", "after", "asis", "bedfirst"):
        rr = [r[state] for r in rows if state in r]
        if not rr:
            continue
        def tot(key, i):
            return sum(x[key][i] for x in rr if key in x and x[key] is not None)
        bf = [x["B_field"] for x in rr if "B_field" in x]
        line = f"   {state}: n {len(rr)}"
        if bf:
            line += (f" | rows, field proper: fields with a vessel on no way {sum(1 for b in bf if b['on_no_way'][0])}, vessels {sum(b['on_no_way'][0] for b in bf)}, mm {sum(b['on_no_way'][1] for b in bf):.3f}"
                     f"; blind ends {sum(b['blind'] for b in bf)}; bare tips {sum(b['bare_tips'] for b in bf)}; islands certain {sum(b['islands'][0] for b in bf)} (mm in the field proper {sum(b['islands'][2] for b in bf):.3f})"
                     f"; one-sided certain with length in the field proper {sum(1 for b in bf for k, v in b['one_sided'].items() if 'certain' in k and v[1] > 0)}")
        if any("own_saved" in x for x in rr):
            line += (f" | own count: field proper fields {sum(1 for x in rr if x['own_field'][0])}, pieces {tot('own_field', 0)}, mm {tot('own_field', 1):.3f}; what is saved fields {sum(1 for x in rr if x['own_saved'][0])}, pieces {tot('own_saved', 0)}, mm {tot('own_saved', 1):.3f}"
                     f"; built box fields {sum(1 for x in rr if x['own_built'][0])}, mm {tot('own_built', 1):.2f}")
        fn = [x["flow_none"] for x in rr if x.get("flow_none") is not None]
        if fn:
            line += f" | no flow by the solve: fields {sum(1 for v in fn if v[0])} of {len(fn)}, vessels {sum(v[0] for v in fn)}, mm {sum(v[1] for v in fn):.3f}"
        br = [x["B_rim"] for x in rr if "B_rim" in x]
        if br:
            line += f" | rows over what is saved less 50 um: fields {sum(1 for b in br if b['on_no_way'][0])}, vessels {sum(b['on_no_way'][0] for b in br)}, mm {sum(b['on_no_way'][1] for b in br):.3f}"
        bs = [x["B_saved"] for x in rr if "B_saved" in x]
        if bs:
            line += f" | rows over what is saved: fields {sum(1 for b in bs if b['on_no_way'][0])} of {len(bs)}, vessels {sum(b['on_no_way'][0] for b in bs)}, mm {sum(b['on_no_way'][1] for b in bs):.3f}, most in one field {max(b['on_no_way'][0] for b in bs)}"
        print(line)
        tips = [x["tips"] for x in rr if x.get("tips")]
        if tips:
            print(f"      drawn tips in the built box: {sum(t[0] for t in tips)}; bare when the ties are made {sum(t[1] for t in tips)}; tied {sum(t[2] for t in tips)}; left bare {sum(t[3] for t in tips)}")
        print(f"      share taken out of what is saved by the removal's record, %: {stat([100 * x['record_share_saved'] for x in rr if x.get('record_share_saved') is not None])}")
        print(f"      seconds: {stat([x['seconds'] for x in rr], 1)}; MB: {stat([x['mb'] for x in rr], 0)}")
        bfl = [x["flow_beds"] for x in rr if x.get("flow_beds")]
        if bfl:
            for bed in ("superficial", "intermediate", "deep"):
                vals = [b[bed] for b in bfl if bed in b]
                if vals:
                    print(f"      blood, {bed} bed, field proper: mean speed mm/s {stat([v[0] for v in vals])}; share of the length below a tenth of the mean {stat([v[1] for v in vals])}")
    # the parts on no way before, in what is saved
    print("   dead parts with a piece in what is saved BEFORE (judge's count; a part is split at drawn nodes): eye: [across mm, mm, mm in the field proper, hangs on]")
    for r in rows:
        if "before" in r and r["before"].get("parts_saved"):
            print(f"      {r['eye']}: " + "; ".join(f"[{q[0]}, {q[1]}, {q[2]}, {q[3]}]" for q in r["before"]["parts_saved"][:5]))
    d = [r for r in rows if r.get("diff")]
    if d:
        took = [r for r in d if r["diff"]["taken"][0]]
        print(f"   the mend took something in {len(took)} of {len(d)} fields: pieces {sum(r['diff']['taken'][0] for r in d)}, mm {sum(r['diff']['taken'][1] for r in d):.3f}, mm in the field proper {sum(r['diff']['taken'][2] for r in d):.3f}; by bed mm: "
              + str({k: round(sum(r['diff']['taken_by_bed'].get(k, [0])[0] for r in d), 3) for k in sorted({k for r in d for k in r['diff']['taken_by_bed']})}))
        print("   parts taken that are wider than 0.5 mm (eye: width mm, mm): " + "; ".join(f"{r['eye']}: {q[0]}, {q[1]}" for r in d for q in r["diff"].get("taken_wide", [])))
        widths = collections.Counter()
        for r in d:
            for k, v in r["diff"]["taken_by_width"].items():
                widths[k] += v[0]
        print("   parts taken, by width of the part (connected pieces of what went): " + str(dict(widths)))
        add = [r for r in d if r["diff"]["added"][0]]
        print(f"   the mend added something in {len(add)} fields: " + "; ".join(f"eye {r['eye']}: {r['diff']['added'][0]} pieces, {r['diff']['added'][1]} mm, roles {sorted(set(q['role'] for q in r['diff']['added_rows']))}, lumen {sorted(set(q['lumen_um'] for q in r['diff']['added_rows']))} um" for r in add))
        for r in add:
            fl = r["after"].get("flow_lonely")
            if fl:
                print(f"      blood in what was added, eye {r['eye']}: {json.dumps({k: v for k, v in fl.items() if isinstance(v, dict)})[:420]}; beds {r['after'].get('flow_beds')}")

# ---- 3. the same tissue
print("\n3. the same tissue (second judge of round 3's same_tissue.py; each comparison both ways)")
groups = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for q in s["same"]:
    name = q["name"]
    variant = "order B" if name.startswith("bedfirst_") else "frozen copy" if name.startswith("after_") else "C: " + name.split("_e")[0].rstrip("0123456789.-_")
    key = (variant, q["region"])
    g = groups[key]
    g[0] += 1; g[1] += q["pieces"][0]; g[2] += sum(q["without"]); g[3] += sum(q["other_lumen"]); g[4] += sum(q["other_label"]); g[5] += int(any(q["without"]) or any(q["other_lumen"]) or any(q["other_label"]))
for key, g in sorted(groups.items()):
    print(f"   {key[0]} | {key[1]}: comparisons {g[0]}, pieces {g[1]}, without the same piece {g[2]}, other lumen {g[3]}, other label {g[4]}, comparisons with a difference {g[5]}")
pairs = collections.Counter()
for q in s["same"]:
    if q["name"].startswith("after_"):
        pairs[q["name"].split("_", 2)[2].rsplit("_", 1)[0] + " | " + q["region"]] += 1
print("   frozen copy, by pair of fields: " + str(dict(sorted(pairs.items()))))
pairs = collections.Counter()
for q in s["same"]:
    if q["name"].startswith("bedfirst_"):
        pairs[q["name"].split("_", 2)[2].rsplit("_", 1)[0] + " | " + q["region"]] += 1
print("   order B, by pair of fields: " + str(dict(sorted(pairs.items()))))

# ---- 4. the second judge's own records
print("\n4. records of the second judge")
for p in sorted(glob.glob(str(J / "rec" / "flowstat" / "sj*.json")) + glob.glob(str(J / "rec" / "flowstat" / "box*.json"))):
    r = json.load(open(p)); b = r.get("the_part_in_the_box", {})
    print("   " + os.path.basename(p)[:-5] + ": part " + json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in b.items() if k != "box"}) + " | beds " + json.dumps({k: [round(v["mean_speed_mm_s"], 3), round(v["share_of_length_below_a_tenth_of_the_mean"], 3)] for k, v in r["beds_field_proper"].items()}))
for p in sorted(glob.glob(str(J / "rec" / "sj" / "*.json"))):
    print("   " + os.path.basename(p) + ": " + json.dumps(json.load(open(p)))[:700])
for p in sorted(glob.glob(str(J / "rec" / "build" / "sj*.json"))):
    r = json.load(open(p)); o = r["own"]; w = r["wiring"]
    j = w.get("joins") or {}
    print(f"   {os.path.basename(p)[:-5]}: centre {r['centre']} side {r['side']} params {r.get('params')} probes {bool(r.get('probes'))} | rows {r['segments']} | own field/saved/built {o['field_proper']['pieces_on_no_way']}/{o['what_is_saved']['pieces_on_no_way']}/{o['built_box']['pieces_on_no_way']}"
          + (f" | joins {j.get('made')} {j.get('by_kind')} longest {round(j.get('longest_mm', 0), 3)} mm" if j.get("made") else "") + f" | {r['seconds_make']} s {r['peak_memory_mb_after_make']} MB")

# ---- 5. the 6 mm fields of eyes 6929 to 6936 (queue sj5) and the edge fields (sj2), field by field
print("\n5. queue sj5: 6 mm at the fovea, eyes 6929 to 6936 (after: the mended copy; before: the prototype as it is, no bed 0, bound 0.5, record only)")
tot = collections.Counter()
for eye in range(6929, 6937):
    pa, pb, pr = J / "rec" / "build" / f"sj6_e{eye}_f6.json", J / "rec" / "build" / f"sj6before_e{eye}_f6.json", J / "rec" / "rows" / f"sj6_e{eye}_f6.json"
    if not pa.exists():
        continue
    a = json.load(open(pa)); o = a["own"]
    line = f"   {eye}: after: own field/saved/built pieces {o['field_proper']['pieces_on_no_way']}/{o['what_is_saved']['pieces_on_no_way']}/{o['built_box']['pieces_on_no_way']}; share taken of what is saved {100 * a['wiring']['share_of_the_length_not_drawn_in_what_is_saved']:.3f} %; taken on a branch wider than 0.5 mm in what is saved {a['wiring']['taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach']}; {a['seconds_make']} s {a['peak_memory_mb_after_make']} MB"
    tot["after_fields"] += 1; tot["after_saved_pieces"] += o["what_is_saved"]["pieces_on_no_way"]; tot["after_built_pieces"] += o["built_box"]["pieces_on_no_way"]
    if pr.exists():
        q = json.load(open(pr))
        f, sv, rim = q["field proper"], q["what is saved"], q["what is saved less a rim of 50 um"]
        line += f" | rows: field proper on no way {f['on_no_way']} ({f['on_no_way_mm']:.3f} mm), blind {f['blind_ends']}, islands certain {f['islands_certain']}, bare tips {f['bare_tips_of_drawn_vessels']}; what is saved {sv['on_no_way']} ({sv['on_no_way_mm']:.3f} mm); less the rim {rim['on_no_way']} ({rim['on_no_way_mm']:.3f} mm)"
        tot["rows_fields"] += 1; tot["rows_field_on_no_way"] += f["on_no_way"]; tot["rows_blind"] += f["blind_ends"]; tot["rows_islands"] += f["islands_certain"]; tot["rows_rim"] += rim["on_no_way"]
    print(line)
    if pb.exists():
        b = json.load(open(pb)); ob = b["own"]
        tot["before_fields"] += 1; tot["before_fields_with_saved"] += int(ob["what_is_saved"]["pieces_on_no_way"] > 0); tot["before_saved_pieces"] += ob["what_is_saved"]["pieces_on_no_way"]
        tot["before_saved_mm_x1000"] += int(round(1000 * ob["what_is_saved"]["mm_on_no_way"])); tot["before_field_mm_x1000"] += int(round(1000 * ob["field_proper"]["mm_on_no_way"]))
        print(f"         before: own field/saved/built pieces {ob['field_proper']['pieces_on_no_way']}/{ob['what_is_saved']['pieces_on_no_way']}/{ob['built_box']['pieces_on_no_way']}; mm field/saved {ob['field_proper']['mm_on_no_way']:.3f}/{ob['what_is_saved']['mm_on_no_way']:.3f}; parts in what is saved: "
              + "; ".join(f"[{q['across_mm']}, {q['mm_in_what_is_saved']}, {q['hangs_on']}]" for q in ob["dead_parts_with_a_piece_in_what_is_saved"][:5]) + f"; share taken {100 * b['wiring']['share_of_the_length_not_drawn_in_what_is_saved']:.3f} %")
print("   sums: " + str(dict(tot)))
print("\n6. the fields of queue sj2 (edge of the fine tissue) and of the first judge's C2 c (mid-periphery) and C3 (far), after the mend: rows in the field proper")
for p in sorted(glob.glob(str(J / "rec" / "rows" / "sjedge_*.json")) + glob.glob(str(J / "rec" / "rows" / "edge_*.json")) + glob.glob(str(J / "rec" / "rows" / "far_*.json")) + glob.glob(str(J / "rec" / "rows" / "tile_*.json")) + glob.glob(str(J / "rec" / "rows" / "spot*.json"))):
    q = json.load(open(p)); f = q["field proper"]; sv = q["what is saved"]
    name = os.path.basename(p)[:-5]
    b = J / "rec" / "build" / f"{name}.json"
    extra = ""
    if b.exists():
        r = json.load(open(b)); o = r["own"]
        extra = f" | centre {r['centre']} | own field/saved/built {o['field_proper']['pieces_on_no_way']}/{o['what_is_saved']['pieces_on_no_way']}/{o['built_box']['pieces_on_no_way']} | widest dead part in the built box {o['widest_dead_part_in_the_built_box'] and (o['widest_dead_part_in_the_built_box']['across_mm'], o['widest_dead_part_in_the_built_box']['mm'], o['widest_dead_part_in_the_built_box']['hangs_on'])}"
    print(f"   {name}: on no way {f['on_no_way']} ({f['on_no_way_mm']:.3f} mm), blind {f['blind_ends']}, islands certain {f['islands_certain']}, bare tips {f['bare_tips_of_drawn_vessels']}; over what is saved {sv['on_no_way']}" + extra)

# ---- 7. share of a bed in its largest connected part (rows of the second judge of round 3, field proper), before and after
print("\n7. share of a bed in its largest connected part, field proper (mean of the eyes; least): before -> after")
for f, label in FIELDS.items():
    rows = [r for r in s["rows"] if r["field"] == f and "before" in r and "after" in r and "B_field" in r["before"] and "B_field" in r["after"]]
    if not rows:
        continue
    out = []
    for bed in ("superficial", "intermediate", "deep"):
        b = [r["before"]["B_field"]["largest_part"].get(bed) for r in rows]; a = [r["after"]["B_field"]["largest_part"].get(bed) for r in rows]
        b = [v for v in b if v is not None]; a = [v for v in a if v is not None]
        if b and a:
            out.append(f"{bed} {np.mean(b):.4f} ({min(b):.4f}) -> {np.mean(a):.4f} ({min(a):.4f})")
    print(f"   {label} (n {len(rows)}): " + "; ".join(out))

# ---- 8. by state of the build: the last peel, dead pieces in the built box
print("\n8. by state, every record of a build: builds; the last peel takes a link in; median and most links; builds with a piece on no way in the built box / in what is saved (judge's count)")
states = collections.defaultdict(list)
for p in sorted(glob.glob(str(J / "rec" / "build" / "*.json"))):
    r = json.load(open(p)); name = os.path.basename(p)[:-5]
    par, probe = r.get("params"), bool(r.get("probes"))
    if r["proto"] == "proto_m" and par is None and not probe:
        key = "the frozen copy as it is (order A)"
    elif r["proto"] == "proto_m" and par == {"bed0": "before"}:
        key = "order B (round 1's bed first, bound 1.0)"
    elif r["proto"] == "proto_0" and par is None and probe:
        key = "before (the prototype, no bed 0, bound 0.5)"
    elif r["proto"] == "proto_0" and par is None and not probe:
        key = "delivered (the prototype as it is)"
    else:
        key = "other (probes, candidates, other halos or parameters)"
    states[key].append((name, r["own"]["links_taken_by_the_last_peel"], r["own"]["built_box"]["pieces_on_no_way"], r["own"]["what_is_saved"]["pieces_on_no_way"], r["side"], r["halo"]))
for key, v in states.items():
    peel = np.array([x[1] for x in v])
    with_dead = [(x[0], x[2]) for x in v if x[2]]
    print(f"   {key}: builds {len(v)}; peel in {int((peel > 0).sum())}; median {np.median(peel[peel > 0]) if (peel > 0).any() else 0}, most {peel.max()}; built box {len(with_dead)}; what is saved {sum(1 for x in v if x[3])}")
    if key.startswith("order B") or key.startswith("the frozen"):
        print(f"      with a piece on no way in the built box: {with_dead}")

# ---- 9. cost of the frozen copy by side (default halo)
print("\n9. cost, builds of the frozen copy as it is with the default halo: side: builds; seconds median (most); MB median (most); the removal's seconds median (most)")
cost = collections.defaultdict(list)
for p in sorted(glob.glob(str(J / "rec" / "build" / "*.json"))):
    r = json.load(open(p))
    if r["proto"] == "proto_m" and r.get("params") is None and not r.get("probes") and r["halo"] == 1.0:
        cost[r["side"]].append((r["seconds_make"], r["peak_memory_mb_after_make"], r["wiring"].get("seconds") or np.nan))
for side, v in sorted(cost.items()):
    a = np.array(v, float)
    print(f"   {side} mm: {len(v)}; {np.median(a[:, 0]):.1f} ({a[:, 0].max():.1f}); {np.median(a[:, 1]):.0f} ({a[:, 1].max():.0f}); {np.nanmedian(a[:, 2]):.1f} ({np.nanmax(a[:, 2]):.1f})")
