"""(second agent) The bed of the nerve fibre layer as laid under each order, eye by eye (pairs of builds of the same field): what it made in what is
saved (capillaries, joins, links, ties), how many tips it took, how much of it the removal took (G) or left on no way (F).  python jc_bedpairs.py"""
import glob, json, os
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
FN = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head"}
def load(st, eye, fld):
    p = J / "rec" / "build" / f"{st}_e{eye}_{fld}.json"
    return json.load(open(p)) if p.exists() else None
print("| field | pairs (eyes) | capillaries + joins of the bed in what is saved, mm: after; first; first over after | links, mm: after; first; ratio | ties of bare tips made by the bed (built box): after; first | tips the pattern ties: after; first | tips left bare in the built box at the end: after; first | of the bed taken by the removal under G or left on no way under F, mm in the built box (in what is saved) |")
print("|---|---|---|---|---|---|---|---|")
for fld in ("f3", "m4", "f6", "d45"):
    eyes = sorted({int(os.path.basename(p).split("_e")[1].split("_")[0]) for p in glob.glob(str(J / "rec" / "build" / f"A_e*_{fld}.json"))})
    rows = []
    for eye in eyes:
        a, f = load("A", eye, fld), load("F", eye, fld)
        if not a or not f or not a.get("nfl_made") or not f.get("nfl_made"):
            continue
        la, lf = a["nfl_made"]["length_in_what_is_saved_mm"], f["nfl_made"]["length_in_what_is_saved_mm"]
        b0 = f["wiring"]["bed0_in_the_graph"]["of_the_bed_on_no_way_after_the_removal"]
        rows.append(dict(eye=eye, bed_a=la["capillaries"] + la["joins"], bed_f=lf["capillaries"] + lf["joins"], link_a=la["links"], link_f=lf["links"],
                         tip_a=a["nfl_tips"]["tips_given_a_tie"], tip_f=f["nfl_tips"]["tips_given_a_tie"], pat_a=a["wiring"]["tips_tied"], pat_f=f["wiring"]["tips_tied"],
                         bare_a=a["nfl_tips"]["tips_left_bare_in_the_built_box"], bare_f=f["wiring"]["tips_left_bare"], dead=b0["mm"], dead_saved=b0["in_what_is_saved"]["mm"]))
    if not rows:
        continue
    def mm(k, d=1):
        v = np.array([r[k] for r in rows], float)
        return f"{v.mean():.{d}f} ({v.min():.{d}f} to {v.max():.{d}f})"
    def ratio(k1, k2):
        v = np.array([r[k1] / r[k2] for r in rows], float)
        return f"{v.mean():.3f} ({v.min():.3f} to {v.max():.3f})"
    print(f"| {FN[fld]} | {len(rows)} ({', '.join(str(r['eye']) for r in rows)}) | {mm('bed_a')}; {mm('bed_f')}; {ratio('bed_f', 'bed_a')} | {mm('link_a')}; {mm('link_f')}; {ratio('link_f', 'link_a')} | {mm('tip_a')}; {mm('tip_f')} | {mm('pat_a')}; {mm('pat_f')} | {mm('bare_a')}; {mm('bare_f')} | {mm('dead', 2)} ({mm('dead_saved', 2)}) |")
