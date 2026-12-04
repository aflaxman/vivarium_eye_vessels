"""(second agent) The superficial parts that only one order holds, part by part (the largest twelve of every field as jb_flowstat.py lists them):
how fast the blood runs in them beside the mean of their bed, and what joins them to the rest.   python jc_blood.py [STATE ...]"""
import glob, json, os, sys
from pathlib import Path
import numpy as np
J = Path(__file__).resolve().parent.parent
states = sys.argv[1:] or ["F", "G"]
FN = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head"}
for st in states:
    for fld in ("f3", "m4", "f6", "d45"):
        rows, eyes, tot_parts, tot_link, tot_mm, listed_mm = [], [], 0, 0, 0.0, 0.0
        for path in sorted(glob.glob(str(J / "rec" / "flowstat" / f"{st}_e*_{fld}.json"))):
            r = json.load(open(path))
            o = r.get("pieces_that_the_other_network_does_not_hold")
            if not o or "superficial_parts" not in o:
                continue
            eyes.append(int(os.path.basename(path).split("_e")[1].split("_")[0]))
            sp = o["superficial_parts"]
            tot_parts += sp["parts"]; tot_link += sp["with_a_link_of_bed_0"]; tot_mm += sp["mm"]
            for part in sp["largest"]:
                rows.append(part); listed_mm += part["mm"]
        if not rows:
            continue
        ratio = np.array([p["over_the_bed_mean"] if p["over_the_bed_mean"] is not None else np.nan for p in rows], float)
        mm = np.array([p["mm"] for p in rows]); slow = np.array([p["share_below_a_tenth_of_the_bed_mean"] or 0.0 for p in rows])
        only_links = np.array([p["joined_by"]["links_of_bed_0"] > 0 and p["joined_by"]["pieces_of_its_own_bed_that_both_networks_hold"] == 0 and p["joined_by"].get("other", 0) == 0 for p in rows])
        no_link = np.array([p["joined_by"]["links_of_bed_0"] == 0 for p in rows])
        def cls(m):
            return f"{int(m.sum())} parts, {mm[m].sum():.1f} mm ({100 * mm[m].sum() / mm.sum():.0f} % of the listed length)"
        print(f"{st} | {FN[fld]} | eyes {eyes} | all parts {tot_parts}, with a link of bed 0 {tot_link}, {tot_mm:.1f} mm; listed (the twelve largest of a field): {len(rows)} parts, {listed_mm:.1f} mm")
        print(f"   mean speed of a part over its bed's mean: below 0.1: {cls(ratio < 0.1)}; 0.1 to 0.5: {cls((ratio >= 0.1) & (ratio < 0.5))}; 0.5 to 1: {cls((ratio >= 0.5) & (ratio < 1))}; 1 and more: {cls(ratio >= 1)}")
        print(f"   parts with more than half of their length below a tenth of the bed's mean: {cls(slow > 0.5)}; parts with under a fifth of it so slow (the bed around has about 0.15): {cls(slow < 0.2)}")
        print(f"   joined to the rest by links of bed 0 and nothing else: {cls(only_links)}; by no link of bed 0: {cls(no_link)}")
