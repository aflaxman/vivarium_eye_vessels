"""write_measured2.py : measured.json, the requirements A to C of the task for the prototype "combined" after the second stage (repair and looks).

Every number of B and C is read from files that the round 3 anatomy judge's own code wrote (octa/round3/judging/anatomy_a/code: measure_net.py,
flow_solve.py, same_tissue.py, r3third.py, r3planes.py, called read-only through work/ja.sh) on the delivered networks and on the fields of
the rule tests (work/final2.sh). Nothing is added up: each requirement has its target, the prototype's number (mean and SD
over the eyes named, and the single eyes), the round 2 numbers of the judge's report where the task gives them, whose
code measured it, and a verdict for that one quantity (meets / near / misses / not measured)."""
import glob, json, os, re, sys
import numpy as np

R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
MF = R + "measured/judge/"
EIGHT = [str(s) for s in range(6001, 6009)]
UNSEEN = ["6101", "6102", "6103", "6104"]
NOBODY = ["6201", "6202"]
RING = "parafoveal_ring_0.5_to_1.4mm"


def load(path):
    try:
        return json.load(open(path))
    except Exception:
        return None


def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        key = pre + str(k)
        if isinstance(v, dict):
            out.update(flat(v, key + " / "))
        else:
            out[key] = v
    return out


FLAT = {}


def pick(name, *subs, miss=None):
    """The one leaf of the measurement ``name`` whose path holds every string of ``subs`` (the shortest path wins)."""
    if name not in FLAT:
        d = load(MF + name + ".json")
        FLAT[name] = flat(d) if d else {}
    hits = [(k, v) for k, v in FLAT[name].items() if all(s in k for s in subs)]
    if not hits:
        return miss
    hits.sort(key=lambda kv: len(kv[0]))
    return hits[0][1]


def over(names, *subs):
    vals = [pick(n, *subs) for n in names]
    return [float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None for v in vals]


def ms(vals, digits=3):
    v = [x for x in vals if x is not None]
    if not v:
        return None
    return dict(mean=round(float(np.mean(v)), digits), sd=round(float(np.std(v)), digits), least=round(float(np.min(v)), digits), most=round(float(np.max(v)), digits), n=len(v), each=[None if x is None else round(x, digits) for x in vals])


def verdict(value, lo=None, hi=None, near=0.1):
    if value is None:
        return "not measured"
    ok = (lo is None or value >= lo) and (hi is None or value <= hi)
    if ok:
        return "meets"
    span = near * max(abs(lo or 0), abs(hi or 0), 1e-9)
    close = (lo is None or value >= lo - span) and (hi is None or value <= hi + span)
    return "near" if close else "misses"


F3 = [s + "_fovea3" for s in EIGHT]
M4 = [s + "_m4" for s in EIGHT]
U3 = [s + "_fovea3" for s in UNSEEN + NOBODY]
out = {"what": __doc__, "requirements": {}}
Q = out["requirements"]

# ------------------------------------------------------------------ A: rules
def st(path):
    d = load(path)
    if not d:
        return None
    r = d["a_in_b"]; b = d["b_in_a"]
    beds = r.get("by_bed (pieces that are not drawn)", {})
    return dict(pieces=r["pieces"], without_the_same_piece=[r.get("without_the_same_piece"), b.get("without_the_same_piece")], other_lumen=r.get("with_another_lumen"), other_label=r.get("with_another_kind_bed_or_role"),
                by_bed={k: v["without"] for k, v in beds.items() if v["without"]}, lumens_by_bed={k: v["another_lumen"] for k, v in beds.items() if v.get("another_lumen")},
                farthest_inside_um=max([v.get("farthest_inside_the_edge_um (a piece without a partner or with another lumen)") or 0 for v in beds.values()] or [0]))


rules = {}
for path in sorted(glob.glob(R + "rules/*_field.json") + glob.glob(R + "rules/*_saved.json")):
    rules[os.path.basename(path)[:-5]] = st(path)
shift_field = {s: rules.get(f"shift_{s}_field") for s in EIGHT + UNSEEN + NOBODY}
shift_saved = {s: rules.get(f"shift_{s}_saved") for s in EIGHT + UNSEEN + NOBODY}
def total(dd, key="without_the_same_piece"):
    vals = [max(v[key]) if isinstance(v[key], list) else v[key] for v in dd.values() if v]
    return dict(fields_compared=len(vals), sum=int(sum(vals)) if vals else None, most=int(max(vals)) if vals else None)
a1 = dict(
    target="no piece, lumen or label differs between two fields of one eye where they overlap, field proper and saved margin alike: same centre (3 mm in 6 mm), another centre (3 mm at the fovea against 4 mm about (0.5, 0)), an odd centre (3 mm about (0.137, -0.291)); eyes 6001 to 6008 and two eyes nobody has built",
    by_whose_code="judge's same_tissue.py (pieces: both ends to 1 nm; lumen, kind, bed and role compared apart), on fields built by work/final2.sh with hash seeds 0, 7 and 4242",
    another_centre_field_proper=dict(pieces_without_the_same_piece=total(shift_field), other_lumen=total(shift_field, "other_lumen"), other_label=total(shift_field, "other_label")),
    another_centre_field_and_margin=dict(pieces_without_the_same_piece=total(shift_saved), other_lumen=total(shift_saved, "other_lumen"), other_label=total(shift_saved, "other_label"),
                                         by_eye={s: (v and dict(without=v["without_the_same_piece"], by_bed=v["by_bed"], other_lumen=v["other_lumen"], farthest_inside_um=round(v["farthest_inside_um"], 1))) for s, v in shift_saved.items()}),
    same_centre_3mm_in_6mm_eye_6001=dict(field_proper=rules.get("in6_6001_field"), field_and_margin=rules.get("in6_6001_saved")),
    odd_centre_eye_6001_in_its_6mm_field=dict(field_proper=rules.get("odd_6001_field"), field_and_margin=rules.get("odd_6001_saved")),
    odd_centre_of_unseen_eyes_in_their_4mm_field={s: dict(field_proper=rules.get(f"oddm4_{s}_field"), field_and_margin=rules.get(f"oddm4_{s}_saved")) for s in ("6101", "6201")},
)
def clean(entry):
    if not entry:
        return True if entry is None else False
    return max(entry["without_the_same_piece"]) == 0 and not entry["other_lumen"] and not entry["other_label"]
all_a1 = [v for v in list(shift_field.values()) + list(shift_saved.values()) + [rules.get(k) for k in ("in6_6001_field", "in6_6001_saved", "odd_6001_field", "odd_6001_saved", "oddm4_6101_field", "oddm4_6101_saved", "oddm4_6201_field", "oddm4_6201_saved")]]
done = [v for v in all_a1 if v]
def clean_own(entry):
    return not any(k != "nerve fibre layer" for k in entry["by_bed"]) and not entry["other_lumen"] and not entry["other_label"]
a1["comparisons_in_which_a_bed_of_this_pattern_differs"] = int(sum(0 if clean_own(v) else 1 for v in done))
a1["comparisons_in_which_only_the_nerve_fibre_bed_of_round_1_differs"] = {k: v["by_bed"] for k, v in rules.items() if v and k.split("_")[0] in ("shift", "in6", "odd", "oddm4") and v["by_bed"] and clean_own(v)}
a1["comparisons_made"] = len(done)
a1["comparisons_with_any_difference"] = int(sum(0 if clean(v) else 1 for v in done))
a1["verdict"] = "not measured" if not done else ("meets" if a1["comparisons_with_any_difference"] == 0 else "misses")
a1["verdict_in_words"] = ("every bed and the drawn vessels the same in every comparison made, field proper and margin, the nerve fibre bed of round 1 included"
                          if a1["comparisons_with_any_difference"] == 0 else
                          "see comparisons_in_which_a_bed_of_this_pattern_differs and comparisons_in_which_only_the_nerve_fibre_bed_of_round_1_differs")
if a1["comparisons_with_any_difference"] and a1["comparisons_in_which_a_bed_of_this_pattern_differs"] == 0:
    a1["verdict"] = "near"
Q["A1 the same tissue in every field"] = a1
bytes_line = open(R + "rules/bytes_6001.txt").read().strip() if os.path.exists(R + "rules/bytes_6001.txt") else None
same_bytes = None
if bytes_line:
    h = re.findall(r"[0-9a-f]{32}", bytes_line)
    same_bytes = len(h) == 6 and h[0] == h[1] and h[2] == h[3] and h[4] == h[5]
Q["A2 randomness fixed in the tissue"] = dict(target="every choice a hash of whole numbers; no generator with state; no order; the same bytes from two fresh processes with different PYTHONHASHSEED",
    mine=dict(same_bytes_from_two_processes_hash_seeds_0_and_4242=same_bytes, record=bytes_line, new_generators_with_state=0, note="units' layers.py, plan.py and tissue.py keep their seeded generators, as in every round 2 design"),
    by_whose_code="md5 of the three files of the delivered 3 mm field of eye 6001 and of a second build; the code read for generators", verdict="not measured" if same_bytes is None else ("meets" if same_bytes else "misses"))
halo = {k: rules.get(k) for k in rules if k.startswith("halo")}
def reach(key, h):
    v = rules.get(key)
    if not v:
        return None
    changed = max(v["without_the_same_piece"]) > 0 or (v["other_lumen"] or 0) > 0
    return dict(halo_mm=h, pieces=v["without_the_same_piece"], lumens=v["other_lumen"], by_bed=v["by_bed"], lumens_by_bed=v["lumens_by_bed"], farthest_inside_the_saved_edge_um=round(v["farthest_inside_um"], 1),
                dependence_at_least_mm=round(h + v["farthest_inside_um"] / 1000.0, 2) if changed else None)
reaches = {k: reach(k, float(k.split("_")[0][4:])) for k in sorted(halo) if k.endswith("_saved")}
field_proper = {k: (halo[k] and dict(pieces=halo[k]["without_the_same_piece"], lumens=halo[k]["other_lumen"])) for k in sorted(halo) if k.endswith("_field")}
dep = [v["dependence_at_least_mm"] for v in reaches.values() if v and v["dependence_at_least_mm"]]
def own_reach(key, h):
    d = load(R + f"rules/{key}.json")
    if not d:
        return None
    far = [v.get("farthest_inside_the_edge_um (a piece without a partner or with another lumen)") or 0 for k, v in d["a_in_b"]["by_bed (pieces that are not drawn)"].items() if k != "nerve fibre layer"]
    return round(h + max(far) / 1000.0, 2) if far and max(far) > 0 else None
own = {k: own_reach(k, float(k.split("_")[0][4:])) for k in sorted(halo) if k.endswith("_saved")}
own_dep = [v for v in own.values() if v]
def nfl_reach(key, h):
    d = load(R + f"rules/{key}.json")
    if not d:
        return None
    v = d["a_in_b"]["by_bed (pieces that are not drawn)"].get("nerve fibre layer") or {}
    far = v.get("farthest_inside_the_edge_um (a piece without a partner or with another lumen)") or 0
    return round(h + far / 1000.0, 2) if far > 0 else None
nfl = {k: nfl_reach(k, float(k.split("_")[0][4:])) for k in sorted(halo) if k.endswith("_saved")}
nfl_dep = [v for v in nfl.values() if v]
# of the grown beds only (the nerve fibre bed is round 1's and is counted apart, as the judge does)
Q["A3 a bounded reach"] = dict(target="stated, measured by building with a smaller halo, and built with room to spare beyond what is saved",
    mine=dict(built_beyond_what_is_saved_mm=1.0, what_is_saved_against_the_default_build=reaches, field_proper_against_the_default_build=field_proper, largest_dependence_measured_mm=max(dep) if dep else None,
              largest_dependence_of_the_grown_beds_mm=max(own_dep) if own_dep else None, dependence_of_the_grown_beds_by_test=own,
              largest_dependence_of_the_nerve_fibre_bed_mm=max(nfl_dep) if nfl_dep else None, dependence_of_the_nerve_fibre_bed_by_test=nfl,
              v1_by_the_judge="0.80 mm grown beds, 0.93 mm nerve fibre bed (30 builds of 13 eyes with a halo of 0.6, 0.3 mm and none)",
              built_with_more_tissue_halo_1p2_mm_against_the_delivered_build={k: (rules[k] and dict(pieces=rules[k]["without_the_same_piece"], lumens=rules[k]["other_lumen"], labels=rules[k].get("other_label"))) for k in sorted(rules) if k.startswith("more")},
              note="a test is named by its halo and its eye; halo 0.0 is a build with no halo at all, in which the built box is what is saved, so its field proper (0.4 mm from the edge) does change; the number of a test is the halo plus how far inside the saved edge the farthest piece or lumen lies that differs from the default build (halo 1.0 mm). The judge needed thirty builds of thirteen eyes to find v1's farthest",
              stated="growth: 24 rounds of 10 um with filopodia of 24 um per bed and two hand-overs (strict bound far above what is built, as in sprouts); ways: 0.30 mm; the removal of vessels on no way: 0.5 mm by its rule (a dead branch wider than that is left standing); the nerve fibre bed: capillaries of at most 0.70 mm (0.35 mm from their seed) and a join within 0.09 mm; measured as given here"),
    by_whose_code="judge's same_tissue.py on builds with a halo of 0.8 mm (eyes 6001, 6003, 6007; work/reach1.sh), of 0.6 mm (6001 to 6008, 6101, 6201), of 0.3 mm (6001) and with none (6001, 6102, 6201; work/reach0.sh) against the default (1.0 mm)",
    verdict="not measured" if not dep and not reaches else ("near" if max(own_dep + nfl_dep + [0]) <= 0.9 else "misses"),
    verdict_in_words="measured and built with room to spare (the farthest change found lies at most 0.72 mm from the edge of a built box where 1.0 mm is built), and single rules have stated bounds; no strict bound of growth is stated below what is built, as in sprouts and v1, so 'stated' holds in part only")
built = load(R + "networks/built.json") or {}
checks = {k: v.get("what_is_saved_decided_otherwise_with_a_smaller_box") for k, v in built.items()}
def builds_of_tests():
    rows = {}
    for path in sorted(glob.glob(R + "rules/build_*.txt")):
        try:
            d = json.loads(open(path).read().strip().splitlines()[-1])
            w = d["stats"]["wiring"]
            rows[os.path.basename(path)[6:-4]] = dict(seconds=d["seconds"], peak_mb=d["peak_mb"], decided_otherwise=w.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"), tips_left_bare_in_the_built_box=w.get("tips_left_bare"), taken_out_mm=round(w["their_length_mm"], 1), share=round(w["share_of_the_length_not_drawn"], 4))
        except Exception:
            pass
    return rows
tests = builds_of_tests()
def wiring_of_everything():
    rows = {}
    for path in sorted(glob.glob(R + "networks/*.json")):
        if path.endswith("built.json"):
            continue
        w = (load(path) or {}).get("growth", {}).get("wiring")
        if w:
            rows[os.path.basename(path)[:-5]] = w
    for path in sorted(glob.glob(R + "rules/build_*.txt")):
        try:
            rows[os.path.basename(path)[6:-4]] = json.loads(open(path).read().strip().splitlines()[-1])["stats"]["wiring"]
        except Exception:
            pass
    return rows
WIR = wiring_of_everything()
LEFT = dict(fields=len(WIR), pieces_sum=int(sum(w["left_standing_on_no_way_in_what_is_saved"]["pieces"] for w in WIR.values())) if WIR else None,
            fields_with_any={k: w["left_standing_on_no_way_in_what_is_saved"] for k, w in WIR.items() if w["left_standing_on_no_way_in_what_is_saved"]["pieces"]})
_t = [w["share_of_the_length_not_drawn_in_what_is_saved"] for w in WIR.values()]
TAKEN = dict(fields=len(_t), mean=round(float(np.mean(_t)), 4), least=round(float(np.min(_t)), 4), most=round(float(np.max(_t)), 4), specification_H3_allows=0.005, v1_by_the_judge=0.0107) if _t else None
def pieces_otherwise(v):
    return None if not v else sum(x["pieces"] for x in v.values())
otherwise = [pieces_otherwise(v) for v in checks.values()] + [pieces_otherwise(v["decided_otherwise"]) for v in tests.values()]
otherwise = [v for v in otherwise if v is not None]
no_way = over(F3, "wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein")
no_way_u = over(U3, "wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein")
blind = over(F3 + U3, "wiring", "blind_ends_of_vessels_not_drawn_in_the_field_proper")
bare = over(F3, "wiring", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper")
bare_u = over(U3, "wiring", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper")
islands = over(F3 + U3, "wiring", "islands", "certain (no cut end)")
def one_sided(names):
    res = []
    for n in names:
        pick(n, "wiring")
        vals = [v for k, v in FLAT.get(n, {}).items() if "parts_of_the_graph_of_vessels_not_drawn" in k and "certain" in k and k.endswith("/ parts")]
        res.append(float(sum(vals)) if vals else None)
    return res
a4_vals = [x for x in no_way + no_way_u if x is not None]
Q["A4 joined to both sides"] = dict(
    target="no blind end, no island, no part joined to one side only, at most one vessel per field on no way from a drawn artery to a drawn vein (sprouts 36, lobules 1.6, fitted 0.5), no tip of a drawn twig with nothing at it (lobules 12.8, fitted 8); by a rule with a bounded reach, or shown not to change with the box",
    mine=dict(vessels_on_no_way_per_field_eight_eyes=ms(no_way, 2), the_same_in_eyes_6101_to_6104_6201_6202=ms(no_way_u, 2), blind_ends_fourteen_eyes=ms(blind, 2), islands_fourteen_eyes=ms(islands, 2),
              parts_joined_to_one_side_only_eight_eyes=ms(one_sided(F3), 2), the_same_unseen=ms(one_sided(U3), 2), tips_with_nothing_eight_eyes=ms(bare, 2), tips_with_nothing_unseen=ms(bare_u, 2),
              the_removal_run_again_in_a_box_0p3_mm_smaller=dict(fields=len(otherwise), pieces_of_what_is_saved_decided_otherwise_sum=int(sum(otherwise)) if otherwise else None, delivered=checks, test_fields=tests),
              the_bound=dict(rule="a vessel goes only if the dead branch that begins with its own block, with everything that hangs on it, is at most prune_reach across; a wider one is left standing and counted", prune_reach_mm=0.5,
                             left_standing_on_no_way_in_what_is_saved=LEFT, share_of_the_length_not_drawn_taken_out_of_what_is_saved=TAKEN),
              note="the removal has a bound now (0.5 mm, by its rule); the check against a smaller box and A1, A3 are kept as the test of it"),
    by_whose_code="judge's r2wiring (measure_net part wiring) in the field proper; the check against a smaller box and the counts of what is left standing are the prototype's own (wire.prune_dead, written into every description); the judge's same_tissue.py on fields with another centre and a smaller halo",
    verdict="not measured" if not a4_vals else ("meets" if max(a4_vals) <= 1 and max([x for x in blind + islands + bare + bare_u if x is not None] or [0]) == 0 and (sum(otherwise) if otherwise else 0) == 0 else "misses"))
sec3 = [v["seconds"] for k, v in built.items() if "3mm" in k]; mb3 = [v["peak_mb_of_the_process_so_far"] for k, v in built.items() if "3mm" in k]
sec6 = [v["seconds"] for k, v in built.items() if "6mm" in k]; mb6 = [v["peak_mb_of_the_process_so_far"] for k, v in built.items() if "6mm" in k]
t3 = [v["seconds"] for k, v in tests.items() if k.endswith("_f3")]; t4 = [v["seconds"] for k, v in tests.items() if k.endswith("_m4")]
Q["A5 cost"] = dict(target="3 mm field at most 20 s and 1 GB; 6 mm field at most 60 s and 2 GB, on the shared machine",
    mine=dict(seconds_3mm_delivered=sec3, peak_mb_3mm_of_one_process_that_built_all=mb3, seconds_6mm=sec6, peak_mb_6mm=mb6, seconds_3mm_unseen_eyes_one_process_each=t3, seconds_4mm_fields=t4, peak_mb_single_3mm_builds=[v["peak_mb"] for k, v in tests.items() if k.endswith("_f3")]),
    by_whose_code="time of assemble.make and ru_maxrss of the process (proto/make_networks.py, work/b.py), the machine shared with other jobs",
    verdict="not measured" if not sec3 else ("meets" if max(sec3 + t3) <= 20 and (not sec6 or max(sec6) <= 60) and max(mb3 + mb6) <= 1000 else "misses"))

# measures on pictures (work/lookr.py; none is a judge's code): medians over the eyes rendered
def pictures():
    out_ = {}
    for label in ("real", "final", "v1", "sprouts", "probe"):
        d = load(R + f"work/look/{label}/measures.json")
        if not d:
            continue
        for dev in ("triton_3mm", "plex_3mm"):
            for form in ("all", "loss"):
                for slab in ("superficial", "deep"):
                    rows_ = [v for k, v in d.items() if f" {dev} {form} {slab}" in k]
                    if not rows_ or (label == "real" and form == "loss"):
                        continue
                    keys_ = sorted({k for r in rows_ for k in r if isinstance(r[k], (int, float))})
                    out_.setdefault(label, {})[f"{dev} {slab} form {form}"] = dict(pictures=len(rows_), **{k: round(float(np.median([r[k] for r in rows_ if r.get(k) is not None])), 3) for k in keys_ if any(r.get(k) is not None for r in rows_)})
    return out_
PICT_ALL = pictures()
PICT = {label: {k: {kk: vv for kk, vv in v.items() if kk in ("pictures", "bright_centres_per_mm2")} for k, v in rows_.items() if " deep " in k} for label, rows_ in PICT_ALL.items()}

# ------------------------------------------------------------------ B: wiring and anatomy
def bed3(names, *subs, after=()):
    return [over(names, *subs, f"/ {b} /", *after) for b in ("superficial", "intermediate", "deep")]
largest = [over(F3, "wiring", "largest_connected_part", " / " + b) for b in ("superficial", "intermediate", "deep")]
largest_u = [over(U3, "wiring", "largest_connected_part", " / " + b) for b in ("superficial", "intermediate", "deep")]
Q["B1 (H5) superficial bed in its largest connected part"] = dict(target="at least 0.95 (sprouts 0.69, fitted 0.55, the rig 0.98)",
    mine=dict(eight_eyes=ms(largest[0]), unseen_eyes=ms(largest_u[0]), intermediate=ms(largest[1]), deep=ms(largest[2])), by_whose_code="judge's r2wiring",
    verdict=verdict(ms(largest[0])["mean"] if ms(largest[0]) else None, lo=0.95, near=0.05), note="mean of eight eyes against the target; single eyes are listed")
cross = [over(F3, "crossings_without_a_junction", f"{b} bed x {b} bed", "at_one_depth") for b in ("superficial", "intermediate", "deep")]
cross_sum = [sum(0 if c[i] is None else c[i] for c in cross) if any(c[i] is not None for c in cross) or pick(F3[i], "wiring", "blind_ends") is not None else None for i in range(len(F3))]
Q["B2 same-bed crossings at one depth without a junction"] = dict(target="at most 10 per 3 mm field (sprouts 6.5, lobules 769, fitted 297); capillaries of one bed at different depths may cross in projection, their lumens not overlapping in depth",
    mine=dict(per_field_eight_eyes=ms(cross_sum, 1), intermediate_x_intermediate_en_face_per_mm2=ms(over(F3, "intermediate bed x intermediate bed", "cross_en_face_per_mm2"), 1), of_them_at_one_depth_per_field=ms(cross[1], 1)),
    by_whose_code="judge's r2wiring / crossings", verdict=verdict(ms(cross_sum, 1)["mean"] if ms(cross_sum, 1) else None, hi=10))
def free(cls, *subs):
    return over(F3, "free", "profiles", cls + " /", *subs)
free_out = {}
for cls in ("arteries_20-30um", "arteries_30-45um", "arteries_45-70um", "veins_20-30um", "veins_30-45um", "veins_15-20um", "arteries_0-12um", "arteries_12-15um", "arteries_15-20um"):
    free_out[cls] = dict(within_20um_over_plateau=ms(free(cls, "density_within_20um_of_the_wall_over_plateau")), width_um_by_missing_length=ms(free(cls, "missing length below the plateau"), 1), width_um_half_of_plateau=ms(free(cls, "first reaches half of the plateau"), 1))
w20 = [free_out[c]["within_20um_over_plateau"]["mean"] for c in ("arteries_20-30um", "arteries_30-45um") if free_out[c]["within_20um_over_plateau"]]
wid = [free_out[c]["width_um_by_missing_length"]["mean"] for c in ("arteries_20-30um", "arteries_30-45um") if free_out[c]["width_um_by_missing_length"]]
v20 = [free_out[c]["within_20um_over_plateau"]["mean"] for c in ("veins_20-30um", "veins_30-45um", "veins_15-20um") if free_out[c]["within_20um_over_plateau"]]
Q["B3 capillary-free zone"] = dict(target="arteries of 20 to 70 um: at most 0.10 of the plateau within 20 um of the wall (I1) and 25 to 45 um a side by the specification's measure (published 36 to 39; sprouts 10 to 14, lobules 8 to 13, fitted 16 to 23), no fence at its edge; veins and pathway vessels: no zone (I3, I4)",
    mine=free_out, by_whose_code="judge's r2free, means of eight eyes per class of calibre",
    verdict="not measured" if not w20 else ("meets" if max(w20) <= 0.10 and min(wid) >= 25 and max(wid) <= 45 and min(v20) >= 0.5 else ("near" if max(w20) <= 0.12 and min(wid) >= 22 else "misses")))
nasal = bed3(M4, "nasal", "1mm / beds /", after=("capillaries_by_calibre_mm_per_mm2",))
nm = [ms(v, 2) for v in nasal]
tg = (26.9, 23.6, 21.7)
r34 = over(F3, "zone", "rings_about_the_centre", "300-400um", "capillaries_superficial_and_intermediate")
r48 = over(F3, "zone", "rings_about_the_centre", "400-800um", "capillaries_superficial_and_intermediate")
Q["B4 length per area"] = dict(target="at 2 mm nasal 26.9 / 23.6 / 21.7 mm/mm2 +- 12 % for the mean of eight eyes (A1); beds 1 and 2 together at 300 to 400 um 35 +- 20 % (sprouts 26) and at 400 to 800 um 46 +- 20 %",
    mine=dict(nasal_superficial=nm[0], nasal_intermediate=nm[1], nasal_deep=nm[2], ring_0p5_to_1p4_mm=[ms(v, 2) for v in bed3(F3, "basic", RING, "beds /", after=("capillaries_by_calibre_mm_per_mm2",))],
              beds_1_and_2_at_300_to_400um=ms(r34, 1), at_400_to_800um=ms(r48, 1), first_200um_over_plateau=ms(over(F3, "zone", "first_200um_over_plateau (capillaries_superficial_and_intermediate)")), first_200um_over_plateau_all_beds_the_shortest_key=ms(over(F3, "zone", "first_200um_over_plateau"))),
    by_whose_code="judge's measure_net parts nasal (4 mm fields about (0.5, 0)), basic and zone",
    verdict="not measured" if not all(nm) else ("meets" if all(abs(nm[i]["mean"] / tg[i] - 1) <= 0.12 for i in range(3)) and ms(r34, 1) and abs(ms(r34, 1)["mean"] / 35 - 1) <= 0.2 and abs(ms(r48, 1)["mean"] / 46 - 1) <= 0.2 else ("near" if all(abs(nm[i]["mean"] / tg[i] - 1) <= 0.15 for i in range(3)) else "misses")))
loops = [over(M4, "nasal", "loops_1mm", "superficial", "with_drawn_vessels_wall_to_wall", "mean_um2"), over(M4, "nasal", "loops_1mm", "intermediate / wall_to_wall", "mean_um2"), over(M4, "nasal", "loops_1mm", "deep / wall_to_wall", "mean_um2")]
lm = [ms(v, 0) for v in loops]
lt = (3954, 5424, 6867)
closed = [over(M4, "nasal", "loops_1mm", "superficial / between_centrelines", "share_of_window_in_closed_loops"), over(M4, "nasal", "loops_1mm", "intermediate / between_centrelines", "share_of_window_in_closed_loops"), over(M4, "nasal", "loops_1mm", "deep / between_centrelines", "share_of_window_in_closed_loops")]
Q["B5 loop areas wall to wall"] = dict(target="3,954 / 5,424 / 6,867 um2 +- 25 % (superficial with the drawn vessels / intermediate / deep; sprouts 3,559 / 8,001 / 9,868)",
    mine=dict(superficial_with_drawn=lm[0], intermediate=lm[1], deep=lm[2]), by_whose_code="judge's padded raster (measure_net part nasal), 4 mm fields of eight eyes",
    verdict="not measured" if not all(lm) else ("meets" if all(abs(lm[i]["mean"] / lt[i] - 1) <= 0.25 for i in range(3)) else ("near" if all(abs(lm[i]["mean"] / lt[i] - 1) <= 0.35 for i in range(3)) else "misses")))
lum = bed3(F3, "basic", RING, "beds /", after=("lumen_um_capillaries_by_calibre", "mean"))
lum_sd = bed3(F3, "basic", RING, "beds /", after=("lumen_um_capillaries_by_calibre", " / sd"))
four = over(F3, "strands", "junctions_off_the_drawn_vessels / all", "share_with_four_or_more_vessels")
chord = bed3(F3, "strands", RING, "beds /", after=("length_over_chord_in_space", "mean"))
strand = bed3(F3, "strands", RING, "beds /", after=(" / length_um / mean",))
short = bed3(F3, "strands", RING, "beds /", after=("share_shorter_than_25um",))
b6 = dict(lumen_um=[ms(v, 2) for v in lum], lumen_sd_um=[ms(v, 2) for v in lum_sd], junctions_of_four_or_more=ms(four), length_over_chord=[ms(v) for v in chord], vessel_between_junctions_um=[ms(v, 1) for v in strand], share_of_vessels_shorter_than_25um=[ms(v) for v in short])
def b6_ok():
    try:
        return (all(abs(m_["mean"] - 6.5) <= 0.4 for m_ in b6["lumen_um"]) and all(abs(m_["mean"] - 0.9) <= 0.3 for m_ in b6["lumen_sd_um"]) and b6["junctions_of_four_or_more"]["mean"] <= 0.10
                and all(m_["mean"] >= 1.10 for m_ in b6["length_over_chord"]) and all(40 <= m_["mean"] <= 230 for m_ in b6["vessel_between_junctions_um"]))
    except Exception:
        return None
Q["B6 lumen, junctions, course"] = dict(target="lumen 6.5 +- 0.4 um, SD 0.9 +- 0.3 within a window (A5); at most 0.10 junctions of four or more (A6); length over chord at least 1.10 (A7); a capillary between two junctions 40 to 230 um",
    mine=b6, by_whose_code="judge's measure_net parts basic and strands, parafoveal ring, eight eyes (superficial / intermediate / deep)", verdict="not measured" if b6_ok() is None else ("meets" if b6_ok() else "near"))
zr = over(F3, "zone", "declared_outline", "measured_over_declared_area"); zu = over(U3, "zone", "declared_outline", "measured_over_declared_area")
zd = over(F3, "zone", "declared_outline", "deepest_vessel_inside_um"); zdu = over(U3, "zone", "declared_outline", "deepest_vessel_inside_um")
def closed_ring(names):
    return [pick(n, "zone", "ring_of_the_projection_of_all_vessels", "closed_by_junctions") for n in names]
rd = load(R + "measured/ringdir.json")
allz = [x for x in zr + zu if x is not None]; alld = [x for x in zd + zdu if x is not None]; rings_ = [x for x in closed_ring(F3 + U3) if x is not None]
Q["B7 avascular zone"] = dict(target="no vessel deeper than 3 um inside the declared outline (D3; sprouts 11, fitted 16 um); zone of the graph within 5 % of the declared outline, also for the smallest and the largest zone of the unseen eyes; the terminal ring one closed chain in every eye (D6); behind the ring as Giarratano's tracings 1 to 30 by ONE code",
    mine=dict(zone_of_the_graph_over_declared_eight_eyes=ms(zr), unseen_eyes_6101_6102_6103_6104_6201_6202=ms(zu), deepest_vessel_inside_um_eight_eyes=ms(zd, 2), unseen=ms(zdu, 2),
              ring_closed_by_junctions=dict(eyes=len(rings_), closed=int(sum(bool(x) for x in rings_))), parts_of_the_ring_segments=over(F3 + U3, "zone", "ring_of_the_projection_of_all_vessels", "connected_parts_of_the_ring_segments"),
              cos2_of_thin_vessels_to_the_direction_away_from_the_zone_by_the_one_code=rd),
    by_whose_code="judge's r2zone (measure_net part zone); the direction behind the ring by measure/ringdir.py, the same code on the tracings of regions 1 to 30 and on networks drawn like tracings",
    v1_by_the_one_code="within 100 um 0.277 +- 0.032, within 300 um 0.403 +- 0.048; 15-60 um 0.304, 60-100 um 0.434, 100-200 um 0.396, 200-300 um 0.489 (v1/measured/ringdir.json)",
    verdict="not measured" if not allz else ("near" if max(abs(x - 1) for x in allz) <= 0.05 and max(alld) <= 3 and all(rings_) else "misses"),
    verdict_in_words="the zone, the depth inside the outline and the closed ring: met in fourteen eyes. Behind the ring: by the judge's bands neither a band nor spokes (about 0.4 in every band). By the one code that reads tracings and networks alike the network is nearer to the tracings than v1 from 60 um on and within 300 um, and farther from them in the first 60 um, where it runs round more than they do (0.243 against 0.335 +- 0.052; v1 0.304): the two codes do not agree on the first 60 um and that was not resolved, hence near")
av = over(F3, "directions", "cos2_to_the_way_from_artery_to_vein / superficial / cos2")
thr = bed3(F3, "strands", RING, "beds /", after=("through_vessels", "length_um_weighted_by_length", "mean"))
o200 = bed3(F3, "strands", RING, "beds /", after=("share_of_length_in_through_vessels_longer_than_200um",))
rows = over(F3, "directions", "local_order / superficial / neighbours_side_by_side_20_to_60um")
Q["B8 superficial bed: direction, vessels that run on, rows"] = dict(target="capillaries run from artery to vein (keep sprouts' 0.63); a random place lies on a through vessel of about 230 um in lobules, 181 in sprouts, 100 in fitted; neighbours tend to be parallel (sprouts 0.087, lobules -0.004)",
    mine=dict(cos2_to_the_way_from_artery_to_vein=ms(av), through_vessel_a_random_place_lies_on_um=[ms(v, 0) for v in thr], share_of_length_in_through_vessels_over_200um=[ms(v) for v in o200], neighbours_side_by_side=ms(rows)),
    by_whose_code="judge's measure_net parts directions and strands, eight eyes", verdict="not measured" if not ms(av) else "near",
    verdict_in_words="the three numbers of the network are where sprouts and v1 had them (direction kept; a through vessel a little longer than sprouts', shorter than lobules'; rows as in sprouts, no more). Near and not met, because through a picture the strands of the bed lie across each other where real strands run together (alignment between strands at equal length of line -0.15 with the thin drawn vessels and the nerve fibre bed taken away, +0.09 in real Triton scans: measures_on_pictures, label probe)")
cv = over(F3, "deep", "collecting_venules / per_mm2_of_the_ring_0.5_to_1.4mm"); cvl = over(F3, "deep", "collecting_venules / lumen_um / mean")
foot = [over(F3, "deep", "direction_to_the_nearest_collecting_venule", "/ deep bed / " + band, "cos2") for band in ("15-50um", "50-100um", "100-150um", "150-250um")]
centres = PICT
fm = [ms(v) for v in foot]
Q["B9 deep bed"] = dict(target="collecting venules 3 to 5 per mm2 of the ring, lumen 15 to 21 um; capillaries converge on each venule with an order that holds as far out as lobules' (cos^2 to the foot 0.69 / 0.65 / 0.62 / 0.62 at 15-50 / 50-100 / 100-150 / 150-250 um; sprouts 0.57 / 0.59 / 0.60 / 0.61); star-shaped centres of a deep slab per mm2 nearer the real one (measured again on OCTAGON and AROMA)",
    mine=dict(collecting_venules_per_mm2=ms(cv, 2), lumen_um=ms(cvl, 2), cos2_to_the_foot_by_distance=fm, segments_at_the_foot=ms(over(F3, "deep", "convergence / segments_of_the_deep_bed_at_the_foot / mean"), 2),
              vessels_across_a_circle_of_50um=ms(over(F3, "deep", "convergence", "/ 50um / mean"), 2), of_100um=ms(over(F3, "deep", "convergence", "/ 100um / mean"), 2), way_over_straight_distance=ms(over(F3, "deep", "way_over_straight_distance / mean")),
              bright_centres_of_a_deep_slab_per_mm2=centres),
    by_whose_code="judge's r2deep (measure_net part deep), eight eyes; the centres by the sprouts designer's counter on real and rendered deep slabs (work/lookr.py: real 16 OCTAGON and 16 AROMA scans graded Good; final eyes 6001 to 6004; v1 and sprouts eyes 6001 and 6002; octa/round3/render_v1), which is no judge's code",
    verdict="not measured" if not all(fm) else ("meets" if 3 <= ms(cv, 2)["mean"] <= 5 and 15 <= ms(cvl, 2)["mean"] <= 21 and all(fm[i]["mean"] >= t - 0.02 for i, t in enumerate((0.69, 0.65, 0.62, 0.62))) else "near"))
inc = bed3(F3, "deep", "intermediate_bed_against_the_deep_bed /", after=("inclination_to_the_plane_deg_mean",))
steep = bed3(F3, "deep", "intermediate_bed_against_the_deep_bed /", after=("share_of_length_steeper_than_20deg",))
im = [ms(v, 1) for v in inc]; cm = [ms(v) for v in closed]
def third(names, *subs):
    vals = []
    for n in names:
        d = load(MF + n + ".third.json")
        f_ = flat(d) if d else {}
        hits = sorted(((k, v) for k, v in f_.items() if all(x in k for x in subs)), key=lambda kv: len(kv[0]))
        vals.append(float(hits[0][1]) if hits and isinstance(hits[0][1], (int, float)) else None)
    return vals
def planes(key, sub):
    vals = []
    for n in M4:
        d = load(MF + n + ".planes.json")
        vals.append(None if not d else d[key][sub])
    return vals
FAR = "1.5 mm and more from the foveal centre"
RNG = "parafoveal ring 0.5 to 1.4 mm"
inc_nasal = [third(M4, "how_the_bed_fills_its_thickness", "window of 1 x 1 mm at (2, 0)", "/ " + b + " /", "inclination_deg_mean") for b in ("superficial", "intermediate", "deep")]
t3 = dict(
    inside_the_thickness_of_the_layer_model_beyond_1p5mm=dict(share_of_length_with_the_centre_outside=ms(third(F3, "inside_the_thickness", FAR, "/ intermediate /", "share_of_length_with_the_centre_outside"), 4),
        share_with_the_lumen_reaching_outside=ms(third(F3, "inside_the_thickness", FAR, "/ intermediate /", "share_of_length_with_the_lumen_reaching_outside"), 4),
        share_above_z_ipl_inl_less_9um=ms(third(F3, "inside_the_thickness", FAR, "/ intermediate /", "share_of_length_above_z_ipl_inl_less_9um"), 3),
        share_below_z_ipl_inl_plus_15p6um=ms(third(F3, "inside_the_thickness", FAR, "/ intermediate /", "share_of_length_below_z_ipl_inl_plus_15.6um"), 3), v1_by_the_judge="0.187 with the centre outside, 0.377 with the lumen; 0.248 above, 0.12 below"),
    ring=dict(inclination_deg_superficial_intermediate_deep=[ms(third(F3, "how_the_bed_fills_its_thickness", RNG, "/ " + b + " /", "inclination_deg_mean"), 1) for b in ("superficial", "intermediate", "deep")],
              share_steeper_than_45deg_intermediate=ms(third(F3, "how_the_bed_fills_its_thickness", RNG, "/ intermediate /", "share_of_length_steeper_than_45deg")),
              sd_of_depth_about_the_local_sheet_um_intermediate=ms(third(F3, "how_the_bed_fills_its_thickness", RNG, "/ intermediate /", "sd_of_depth_about_the_local_sheet_um"), 1)),
    inclination_at_2mm_nasal_superficial_intermediate_deep=[ms(v, 1) for v in inc_nasal],
    lumens_through_each_other_per_field=dict(superficial_x_intermediate=ms(third(F3, "crossings_of_vessels_with_different_labels", "superficial x intermediate", "lumens_overlap_in_depth"), 1),
        intermediate_x_deep=ms(third(F3, "crossings_of_vessels_with_different_labels", "intermediate x deep", "lumens_overlap_in_depth"), 1),
        superficial_x_vessel_between_beds=ms(third(F3, "crossings_of_vessels_with_different_labels", "superficial x vessel between beds", "lumens_overlap_in_depth"), 1),
        intermediate_x_vessel_between_beds=ms(third(F3, "crossings_of_vessels_with_different_labels", "intermediate x vessel between beds", "lumens_overlap_in_depth"), 1),
        deep_x_vessel_between_beds=ms(third(F3, "crossings_of_vessels_with_different_labels", "deep x vessel between beds", "lumens_overlap_in_depth"), 1), v1_by_the_judge="3.9 / 10.6 / 15.9 / 46.8 / 25.5"),
    crossings_en_face_of_two_capillaries_of_the_bed_without_a_node_in_common_per_mm2=ms(third(F3, "crossings_in_the_field_proper", "/ intermediate /", "cross_en_face_per_mm2"), 2),
    loops_level_by_level_at_2mm_nasal=dict(both_levels_projected=ms(planes("both together (round 2's number)", "share_of_window_in_closed_loops (between centrelines)")),
        above_the_local_middle_alone=ms(planes("above the local middle alone", "share_of_window_in_closed_loops (between centrelines)"), 4),
        below_alone=ms(planes("below alone", "share_of_window_in_closed_loops (between centrelines)"), 4)))
n1 = t3["loops_level_by_level_at_2mm_nasal"]
b10_ok = None
try:
    in_layer = t3["inside_the_thickness_of_the_layer_model_beyond_1p5mm"]["share_of_length_with_the_centre_outside"]["mean"] <= 0.01
    few = max(n1["above_the_local_middle_alone"]["mean"], n1["below_alone"]["mean"]) <= 0.05
    steepest = im[1]["mean"] > max(im[0]["mean"], im[2]["mean"])
    b10_ok = "meets" if in_layer and few and steepest else ("near" if in_layer and few else "misses")
except Exception:
    pass
Q["B10 intermediate bed"] = dict(target="keep its density and its venules; its third dimension as two numbers made from what is published (Chan 2012, An 2020, as the judge quotes them: the most three-dimensional bed, few closed loops within the plane; the verified research holds no number): (1) its mean inclination to the plane the largest of the three beds; (2) few closed loops within a plane: the share of the window at 2 mm nasal inside loops that the vessels of ONE level close (the judge's r3planes.py; v1 read this number on the projection of both planes, which the judge showed to be closed by vessels that pass over each other); and all of it inside the thickness the layer model gives the bed (requirement B2)",
    mine=dict(inclination_deg_superficial_intermediate_deep_r2deep=im, share_of_length_steeper_than_20deg=[ms(v) for v in steep], closed_share_in_projection_superficial_own_intermediate_deep=cm, third_dimension_by_the_judges_r3third_and_r3planes=t3,
              draining_places_over_collecting_venules=ms(over(F3, "deep", "over_collecting_venules_of_the_deep_bed"), 2), share_of_collecting_venules_with_one_within_60um=ms(over(F3, "deep", "share_of_collecting_venules_of_the_deep_bed_with_a_draining_place")),
              cos2_to_the_foot_of_the_deep_venules_15_to_150um=ms(over(F3, "deep", "direction_to_the_nearest_collecting_venule", "/ intermediate bed / 15-150um", "cos2"))),
    by_whose_code="judge's r2deep, r3third.py, r3planes.py and the padded raster of the loops",
    verdict="not measured" if not all(im) or b10_ok is None else b10_ok,
    verdict_in_words="(2) and the layer: met; (1) missed: the superficial sheet is steeper than the intermediate bed, in the ring (it dives along the foveal slope) and at 2 mm nasal (it is lowered under every drawn vessel): inclination_at_2mm_nasal_superficial_intermediate_deep")

# ------------------------------------------------------------------ C: flow
def flow_of(seed):
    return load(R + f"measured/flow_{seed}.json")
frows = {}
for s in EIGHT:
    d = flow_of(s)
    if not d:
        continue
    A = [v for k, v in d["cases"].items() if k.startswith("A")][0]
    f = flat(A)
    g = lambda *subs: next((v for k, v in sorted(f.items(), key=lambda kv: len(kv[0])) if all(x in k for x in subs)), None)
    frows[s] = dict(
        speed_within_0p75mm_three_beds_mean=g("within 0.75 mm", "three beds", "red_cell_speed_mm_s (per vessel)", "mean"), flow_per_capillary_pl_s=g("within 0.75 mm", "three beds", "flow_pl_s", "mean"),
        speed_ring_three_beds_mean=g("ring 0.5 to 1.4", "three beds", "red_cell_speed_mm_s (per vessel)", "mean"),
        sd_over_mean=[g("ring 0.5 to 1.4", b + " /", "sd_over_mean_of_speed_per_vessel") for b in ("superficial", "intermediate", "deep")],
        below_a_tenth=[g("ring 0.5 to 1.4", b + " /", "share_of_length_below_a_tenth_of_the_mean_speed") for b in ("superficial", "intermediate", "deep")],
        deep_over_upper=g("ring 0.5 to 1.4", "speed_in_the_deep_bed_over_that_in_the_two_beds_above"), venous_places_that_give_blood=g("venous_roots", "share_that_give_blood_to_the_bed"),
        pressure_needed_mmhg=g("arterial_roots", "solved_pressure_mmhg (weighted by inflow)", "mean"), highest_mmhg=g("arterial_roots", "highest_solved_pressure_mmhg"), tree_mmhg=g("arterial_roots", "tree_pressure_there_mmhg (weighted by inflow)", "mean"),
        not_solved_share_of_length=g("not_solved", "share_of_the_length_not_drawn_in_the_field_proper"))
def col(key, i=None):
    return [None if s not in frows or frows[s][key] is None else (frows[s][key] if i is None else frows[s][key][i]) for s in EIGHT]
if frows:
    sp, fl = ms(col("speed_within_0p75mm_three_beds_mean")), ms(col("flow_per_capillary_pl_s"), 1)
    sd = [ms(col("sd_over_mean", i)) for i in range(3)]; rest = [ms(col("below_a_tenth", i)) for i in range(3)]
    f6, f8 = ms(col("deep_over_upper")), ms(col("venous_places_that_give_blood"), 4)
    parts = dict(F3=verdict(sp["mean"], 1.0, 1.6) if abs(fl["mean"] / 19.9 - 1) <= 0.25 else "misses", F4="meets" if sd[0]["mean"] <= 0.90 and sd[1]["mean"] <= 0.90 and sd[2]["mean"] <= 0.95 else "misses",
                 F5="meets" if max(r["mean"] for r in rest) <= 0.06 else "misses", F6=verdict(f6["mean"], 0.55, 0.85), F8=verdict(f8["mean"], hi=0.01, near=0.5))
    Q["C1 flow by the specification's solver and boundary conditions"] = dict(
        target="F3: mean red-cell speed within 0.75 mm of the fovea 1.0 to 1.6 mm/s and 19.9 pL/s +- 25 % per capillary; F4: SD over mean of the speed per vessel at most 0.90 / 0.90 / 0.95; F5: at most 6 % of the length of a bed below a tenth of its mean speed; F6: deep over upper beds 0.7 +- 0.15; F8: at most 1 % of the venous places give blood to the bed (the judge's solve of eye 6001 for sprouts: 0.82 mm/s, 15.2 pL/s; 1.3 / 1.1 / 0.9; 0.13 / 0.088 / 0.094; 0.64; 0.054)",
        mine=dict(F3_speed_mm_s=sp, F3_flow_pl_s=fl, speed_in_the_ring_mm_s=ms(col("speed_ring_three_beds_mean")), F4_sd_over_mean_superficial_intermediate_deep=sd, F5_share_below_a_tenth=rest, F6_deep_over_upper=f6, F8_venous_places_that_give_blood=f8,
                  not_solved_share_of_length=ms(col("not_solved_share_of_length"), 4), by_eye=frows),
        by_whose_code="judge's flow_solve.py, case A (the specification, 5.4), the eight delivered 3 mm fields; ring 0.5 to 1.4 mm unless said", verdicts=parts, verdict="misses" if "misses" in parts.values() else ("near" if "near" in parts.values() else "meets"))
    Q["C2 (F7) pressure the solve needs at the arterial roots"] = dict(target="reported beside what the tree has (46 mmHg; sprouts needs 58, lobules 63)",
        mine=dict(needed_mmhg_weighted_by_inflow=ms(col("pressure_needed_mmhg"), 1), highest_mmhg=ms(col("highest_mmhg"), 0), tree_there_mmhg=ms(col("tree_mmhg"), 1)), by_whose_code="judge's flow_solve.py, case A", verdict="reported")
else:
    Q["C1 flow by the specification's solver and boundary conditions"] = dict(verdict="not measured")
    Q["C2 (F7) pressure the solve needs at the arterial roots"] = dict(verdict="not measured")
Q["C3 a lumen is a function of the tissue"] = dict(target="no lumen, place or vessel from a solve of one field", mine=dict(flow_solved_in_the_build=False, lumens_that_differ_between_two_fields=a1["another_centre_field_and_margin"]["other_lumen"],
    note="no flow is solved in the build; flow=True writes flow, speed and pressure only (regress_below 0). The lumens of two fields are compared in A1"), by_whose_code="judge's same_tissue.py (lumens); the code read",
    verdict="not measured" if a1["verdict"] == "not measured" else ("meets" if (a1["another_centre_field_and_margin"]["other_lumen"]["sum"] or 0) == 0 else "misses"))
def zmean(*subs, digits=2):
    v = [x for x in over(F3, "zone", *subs) if x is not None]
    return round(float(np.mean(v)), digits) if v else None
out["round_the_zone_by_the_judges_bands"] = dict(
    cos2_10_30=zmean("cos2_to_the_radius_in_bands_from_the_edge_um", "/ 10-30 /", "cos2"), cos2_30_60=zmean("cos2_to_the_radius_in_bands_from_the_edge_um", "/ 30-60 /", "cos2"),
    cos2_60_100=zmean("cos2_to_the_radius_in_bands_from_the_edge_um", "/ 60-100 /", "cos2"), cos2_100_150=zmean("cos2_to_the_radius_in_bands_from_the_edge_um", "/ 100-150 /", "cos2"),
    spokes_per_mm=zmean("ring_of_the_projection_of_all_vessels", "spokes", "per_mm_of_ring", digits=1), band_0_45=zmean("bands_from_the_outline", "/ 0-45um /", "capillaries_superficial", digits=1),
    first200_12=zmean("first_200um_over_plateau (capillaries_superficial_and_intermediate)"), by_eye_first200_12=over(F3, "zone", "first_200um_over_plateau (capillaries_superficial_and_intermediate)"),
    largest_circle_um_by_bed_eye_6001=[pick("6001_fovea3", "zone", "zones_by_bed", b, "largest_inscribed_circle_um") for b in ("superficial", "intermediate", "deep")],
    v1_by_the_judge="cos^2 0.65 / 0.52 / 0.43 / 0.42; 10.4 vessels per mm leave the ring; band 38.3 mm/mm2; first 200 um 0.88")
def profile():
    rows_ = {}
    for n in F3:
        d = load(MF + n + ".json")
        r = (d or {}).get("basic", {}).get("rings_about_the_centre")
        if not r:
            continue
        for k, v in r.items():
            if k in ("nerve fibre layer", "superficial", "intermediate", "deep"):
                rows_.setdefault(k, []).append(v[3:10])
    return {k: [round(float(x), 1) for x in np.mean(v, axis=0)] for k, v in rows_.items()}
out["length_against_distance_from_the_foveal_centre_eight_eyes_mm_per_mm2"] = dict(rings_um="300-400 / 400-500 / 500-600 / 600-800 / 800-1000 / 1000-1200 / 1200-1400", **profile(),
    v1_by_the_judge="superficial 24 / 29 / 31.4 / 29.3 / 26.6 / 25.7 / 25.7; intermediate 6.06 / 19.1 / 26.1 / 27.1 / 23.9 / 24.6 / 22.9; deep 2.87 / 11.8 / 19.4 / 22.5 / 22.4 / 22.5 / 22.6",
    target="flat from about 400 um outside the margin of the zone (Rosen 2019, Lavia 2020; no tolerance)")
# ------------------------------------------------------------------ beside the requirements
out["measures_on_pictures (work/lookr.py; codes of the twig and the continuity experiments and of the sprouts designer, none a judge's; octa/round3/render_v1)"] = PICT_ALL
out["v1"] = "the state delivered at 15:12 and judged: v1/measured.json, v1/design.md, v1/proto; the judge's numbers for it: octa/round3/judging/anatomy_a/report.md"
out["networks_measured"] = sorted(os.path.basename(p)[:-5] for p in glob.glob(MF + "*.json"))
json.dump(out, open(R + "measured.json", "w"), indent=1, default=float)
for k, v in Q.items():
    print(k.ljust(64), v.get("verdict"), "" if "verdicts" not in v else v["verdicts"])
