"""Task 4: are the parts that order after takes the same parts in a smaller field of the same eye?

    cn_cut.py OUT.json LARGE_TAG SMALL_TAG [SMALL_TAG ...]     tags are the field names of work/nets/<STATE>_e<EYE>_<TAG>; EYE from the env EYE

For each smaller field: the pieces that one state holds and order after does not (cn_lib.only_in), taken in the LARGE field and
kept where their middle lies in what the SMALL field saves, against the same set taken in the SMALL field itself. Also the plain
question of rule A1 for each state: every piece of the small network against the pieces of the large one with their middle in
what the small one saves (by the two ends, 1 nm)."""
import json
import os
import sys

import numpy as np

import cn_lib as L

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
eye = os.environ["EYE"]
out, large, smalls = sys.argv[1], sys.argv[2], sys.argv[3:]
states = [s for s in ("D", "A", "G") if os.path.exists(f"{M}/work/nets/{s}_e{eye}_{large}_segments.parquet")]
nets = {(s, f): L.load(f"{M}/work/nets/{s}_e{eye}_{f}") for s in states for f in [large] + smalls if os.path.exists(f"{M}/work/nets/{s}_e{eye}_{f}_segments.parquet")}
L.give_ids(list(nets.values()))
res = {"eye": int(eye), "large": large, "fields": {}}
for small in smalls:
    block = {}
    for s in states:
        if (s, small) not in nets:
            continue
        big, sm = nets[(s, large)], nets[(s, small)]
        half = sm["side"] / 2 + sm["margin"]
        inbox = (np.abs(big["mx"] - sm["cx"]) <= half) & (np.abs(big["my"] - sm["cy"]) <= half)
        a_only = ~np.isin(big["pid"][inbox], sm["pid"])
        b_only = ~np.isin(sm["pid"], big["pid"][inbox])
        # pieces at the very edge of the box may differ by which side of it their middle is rounded to: say how far inside they lie
        edge_b = np.minimum(half - np.abs(sm["mx"] - sm["cx"]), half - np.abs(sm["my"] - sm["cy"]))[b_only]
        edge_a = np.minimum(half - np.abs(big["mx"] - sm["cx"]), half - np.abs(big["my"] - sm["cy"]))[inbox][a_only]
        block[f"rule A1, state {s}"] = {"pieces_of_the_large_field_in_what_the_small_saves": int(inbox.sum()), "pieces_of_the_small_field": int(len(sm["pid"])),
                                        "in_the_large_and_not_in_the_small": int(a_only.sum()), "in_the_small_and_not_in_the_large": int(b_only.sum()),
                                        "mm_of_these": [round(float(big["len3"][inbox][a_only].sum()), 4), round(float(sm["len3"][b_only].sum()), 4)],
                                        "deepest_of_these_inside_the_box_mm": [round(float(edge_a.max()), 4) if a_only.any() else None, round(float(edge_b.max()), 4) if b_only.any() else None],
                                        "lumens_differ_among_the_shared": None}
        # lumens and labels of the shared pieces
        order = np.argsort(big["pid"])
        at = np.clip(np.searchsorted(big["pid"][order], sm["pid"]), 0, len(order) - 1)
        found = big["pid"][order][at] == sm["pid"]
        j = order[at[found]]
        block[f"rule A1, state {s}"]["lumens_differ_among_the_shared"] = int((big["radius"][j] != sm["radius"][found]).sum())
        block[f"rule A1, state {s}"]["labels_differ_among_the_shared (kind, bed, role)"] = int(((big["kind"][j] != sm["kind"][found]) | (big["bed"][j] != sm["bed"][found]) | (big["role"][j] != sm["role"][found])).sum())
    for first in ("D", "G"):
        if (first, small) not in nets or ("A", small) not in nets:
            continue
        fb, ab, fs, as_ = nets[(first, large)], nets[("A", large)], nets[(first, small)], nets[("A", small)]
        lb, cb = L.only_in(fb, ab)
        ls, cs = L.only_in(fs, as_)
        half = fs["side"] / 2 + fs["margin"]
        inbox = (np.abs(fb["mx"] - fs["cx"]) <= half) & (np.abs(fb["my"] - fs["cy"]) <= half)
        for bed, label in ((1, "superficial"), (0, "nerve fibre layer"), (4, "between beds")):
            if bed != 1 and first == "D":
                continue
            tb = lb & ~cb & ~fb["drawn"] & (fb["bed"] == bed) & inbox
            ts = ls & ~cs & ~fs["drawn"] & (fs["bed"] == bed)
            only_b = tb & ~np.isin(fb["pid"], fs["pid"][ts])
            only_s = ts & ~np.isin(fs["pid"], fb["pid"][tb])
            pb, ps = L.parts(fb, np.flatnonzero(tb)), L.parts(fs, np.flatnonzero(ts))
            block[f"what {first} holds and A does not, {label}"] = {
                "taken_in_the_large_field_where_the_small_saves: pieces, mm, parts": [int(tb.sum()), round(float(fb["len3"][tb].sum()), 4), len(pb)],
                "taken_in_the_small_field: pieces, mm, parts": [int(ts.sum()), round(float(fs["len3"][ts].sum()), 4), len(ps)],
                "taken_in_the_large_only: pieces, mm": [int(only_b.sum()), round(float(fb["len3"][only_b].sum()), 4)],
                "taken_in_the_small_only: pieces, mm": [int(only_s.sum()), round(float(fs["len3"][only_s].sum()), 4)],
                "the_parts_have_the_same_lengths": sorted(round(p["mm"], 6) for p in pb) == sorted(round(p["mm"], 6) for p in ps)}
    res["fields"][small] = block
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res, indent=1))
