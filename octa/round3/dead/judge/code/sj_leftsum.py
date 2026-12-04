"""Second judge: the records of code/sj_left.py summed (rec/left/*.json -> work/sj_left.md and work/sj_left.json).

Every record is one build of the frozen copy in which the copy's own decision was held: the branches by the rule's own
measure, what was left standing, and the same rule asked again. The strings under "marks" fill the findings."""

import json
import math
from pathlib import Path

J = Path(__file__).resolve().parents[1]
NAMES = {"f6": "6 mm at the fovea", "xs": "3 mm, superior edge (0, 6.5)", "xi": "3 mm, inferior edge (0, -6.5)", "xt": "3 mm, temporal edge (-8.8, 0)",
         "xn": "3 mm, nasal edge (8.8, 0)", "xq": "3 mm, the specification's temporal field (-4.24, 4.24)", "t33": "6 mm about (3, 3), a tile of a 12 mm field"}
JUDGING = {6701, 6702, 6801, 6802, 6803, 6804} | set(range(6921, 6937))


def short(hangs: str, veins: int) -> str:
    if hangs.startswith("the sink"):
        return f"{veins} places of drawn veins only" if veins != 1 else "one place of a drawn vein"
    if hangs.startswith("the source"):
        return "places of drawn arteries only"
    if hangs.startswith("nothing"):
        return "an island"
    if hangs.startswith("one node"):
        return "one node of a live vessel"
    return hangs


rows = []
for path in sorted((J / "rec" / "left").glob("*.json")):
    r = json.loads(path.read_text())
    eye, field = int(path.stem.split("_")[1][1:]), path.stem.split("_")[2]
    br = r["branches_wider_than_half_a_mm_or_left"]
    wide = [q for q in br if q["width_of_the_whole_branch_mm"] > 0.5]
    left = [q for q in br if q["left"]["links"] > 0]
    again = r["the_rule_asked_again"]
    rows.append(dict(
        eye=eye, field=field, widest_taken=r["widest_branch_taken_out_mm"],
        wide=[dict(width=q["width_of_the_whole_branch_mm"], hangs=short(q["hangs_on"], q["places_of_drawn_veins_in_it"]), mm=q["mm"], mm_saved=q["mm_in_what_is_saved"],
                   box=q["box_of_its_links"],
                   inside_mm=round(min(q["box_of_its_links"][0] - r["box"][0], r["box"][2] - q["box_of_its_links"][2], q["box_of_its_links"][1] - r["box"][1],
                                       r["box"][3] - q["box_of_its_links"][3]), 4)) for q in wide],
        left_links=r["links_left"], left_mm=r["mm_left"], left_saved_mm=r["mm_left_in_what_is_saved"],
        left_diag=[round(math.hypot(q["left"]["box"][2] - q["left"]["box"][0], q["left"]["box"][3] - q["left"]["box"][1]), 4) for q in left],
        left_whole=[q["width_of_the_whole_branch_mm"] for q in left],
        again_links=again[0]["links_that_go"] if again else 0, again_mm=again[0]["mm"] if again else 0.0,
        third_links=again[1]["links_that_go"] if len(again) > 1 else 0, seconds=r["seconds_make"]))

lines = ["| eye | field | branches wider than 0.5 mm in the built box (with a piece in what is saved) | the widest, mm (the widest with a piece in what is saved) | "
         "left standing: links, mm (what is left, mm across; the whole branch, mm across) | the same rule asked again takes |", "|---|---|---|---|---|---|"]
for w in sorted(rows, key=lambda q: (q["field"] != "f6", q["field"], q["eye"])):
    saved = [b for b in w["wide"] if b["mm_saved"] > 0]
    left = (f"{w['left_links']}, {w['left_mm']:.2f} ({', '.join(f'{d:.2f}' for d in w['left_diag'])}; {', '.join(f'{d:.2f}' for d in w['left_whole'])})" if w["left_links"] else "0")
    again = f"{w['again_links']} links, {w['again_mm']:.2f} mm; a third time {w['third_links']}" if w["again_links"] else "0"
    lines.append(f"| {w['eye']}{'' if w['eye'] in JUDGING else ' (shaping eye)'} | {NAMES.get(w['field'], w['field'])} | {len(w['wide'])} ({len(saved)}) | "
                 f"{max((b['width'] for b in w['wide']), default=0.0):.3f} ({max((b['width'] for b in saved), default=0.0):.3f}) | {left} | {again} |")


def census(group: list[dict]) -> dict:
    allw = sorted(((b["width"], w["eye"], b["hangs"], b["mm_saved"] > 0, b["inside_mm"]) for w in group for b in w["wide"]), reverse=True)
    savedw = [v for v in allw if v[3]]
    per_eye = [len(w["wide"]) for w in group]
    return dict(builds=len(group), wide=len(allw), wide_saved=len(savedw), eyes_with_wide_saved=len({v[1] for v in savedw}), over_075=sum(v[0] > 0.75 for v in allw),
                over_075_saved=sum(v[0] > 0.75 for v in savedw), over_1=sum(v[0] > 1.0 for v in allw), widest=allw[:4], widest_saved=savedw[:4],
                halo=sum(not v[3] for v in allw), halo_at_edge=sum((not v[3]) and v[4] < 0.1 for v in allw),
                per_build=(min(per_eye), max(per_eye)) if per_eye else (0, 0), left_builds=sum(w["left_links"] > 0 for w in group), again_builds=sum(w["again_links"] > 0 for w in group))


f6 = [w for w in rows if w["field"] == "f6" and w["eye"] in JUDGING]
edge = [w for w in rows if w["field"] in ("xs", "xi", "xt", "xn", "xq")]
cf, ce = census(f6), census(edge)
marks = {}
marks["LEFT_N"] = str(len(rows))
marks["LEFT_F6N"] = str(len(f6))
marks["LEFT_ZERO"] = str(sum(w["left_links"] == 0 and w["again_links"] == 0 for w in rows))
per_eye = []
for w in sorted(f6, key=lambda q: q["eye"]):
    saved = sorted((b for b in w["wide"] if b["mm_saved"] > 0), key=lambda b: -b["width"])
    if saved:
        per_eye.append(f"eye {w['eye']}: " + ", ".join(f"{b['width']:.3f} ({b['hangs']}; {b['mm_saved']:.2f} mm)" for b in saved))
marks["WIDE_LIST"] = "; ".join(per_eye)
widths = [b["width"] for w in f6 for b in w["wide"] if b["mm_saved"] > 0]
marks["WIDE_RANGE"] = f"{min(widths):.2f} to {max(widths):.2f}" if widths else "-"
marks["WIDE_N"] = f"{cf['wide_saved']} branches in {cf['eyes_with_wide_saved']} of {cf['builds']} eyes"
if cf["builds"]:
    w0 = cf["widest"][0]
    marks["CENSUS_F6"] = (f"in the built boxes of the 6 mm fields of {cf['builds']} judging eyes there are {cf['wide']} dead branches wider than 0.5 mm ({cf['per_build'][0]} to {cf['per_build'][1]} per eye), "
                          f"{cf['wide_saved']} of them with a piece in what the field saves, in {cf['eyes_with_wide_saved']} eyes; {cf['over_075']} are wider than 0.75 mm ({cf['over_075_saved']} with a piece in what is saved) and "
                          f"{'none is' if cf['over_1'] == 0 else str(cf['over_1']) + ' are'} wider than 1.0 mm; the widest is {w0[0]:.3f} mm ({w0[2]}, in the halo of eye {w0[1]})"
                          if not w0[3] else
                          f"in the built boxes of the 6 mm fields of {cf['builds']} judging eyes there are {cf['wide']} dead branches wider than 0.5 mm ({cf['per_build'][0]} to {cf['per_build'][1]} per eye), "
                          f"{cf['wide_saved']} of them with a piece in what the field saves, in {cf['eyes_with_wide_saved']} eyes; {cf['over_075']} are wider than 0.75 mm and "
                          f"{'none is' if cf['over_1'] == 0 else str(cf['over_1']) + ' are'} wider than 1.0 mm; the widest is {w0[0]:.3f} mm ({w0[2]}, eye {w0[1]})")
    marks["CENSUS_F6"] += (f". Of the {cf['halo']} that lie in the halos alone, {cf['halo_at_edge']} reach to within 0.1 mm of the edge of the built box or beyond it: they are the cut of the box, "
                           f"not tissue (a field that holds the place grows its beds there)")
    marks["CENSUS_F6_WIDEST_SAVED"] = f"{cf['widest_saved'][0][0]:.3f}" if cf["widest_saved"] else "-"
    marks["CENSUS_F6_HALO"] = ", ".join(f"{v[0]:.2f} (eye {v[1]}, {v[2]})" for v in cf["widest"] if not v[3] and v[0] > 0.75) or "none wider than 0.75 mm"
if ce["builds"]:
    marks["CENSUS_EDGE"] = (f"in the built boxes of the {ce['builds']} edge fields there are {ce['wide']} dead branches wider than 0.5 mm ({ce['per_build'][0]} to {ce['per_build'][1]} per field), {ce['wide_saved']} with a piece in "
                            f"what the field saves; {ce['over_075']} are wider than 0.75 mm and {ce['over_1']} wider than 1.0 mm; the widest: "
                            + ", ".join(f"{v[0]:.2f} (eye {v[1]}, {v[2]}{', in what is saved' if v[3] else (', at the edge of the built box' if v[4] < 0.1 else ', in the halo, ' + format(v[4], '.2f') + ' mm inside the built box')})"
                                        for v in ce["widest"])
                            + f"; of the {ce['halo']} in the halos alone, {ce['halo_at_edge']} reach to within 0.1 mm of the edge of the built box or beyond it")
out = dict(rows=rows, census_f6=cf, census_edge=ce, marks=marks)
(J / "work" / "sj_left.md").write_text("\n".join(lines) + "\n")
(J / "work" / "sj_left.json").write_text(json.dumps(out, indent=1) + "\n")
print("\n".join(lines))
print()
for k, v in marks.items():
    print(k, "=", v)
