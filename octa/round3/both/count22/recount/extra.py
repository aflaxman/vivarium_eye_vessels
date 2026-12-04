"""Further checks of my own: what 'the superficial bed' of the colleague's shares is made of, the
lengths in the plane, the difference of the beds without any matching of pieces, the checksums of
the kept files, and the records of the five eyes that were not built again.

usage: extra.py KEEP_DIR RECORDS.json CHECKER_REC_DIR
"""
import hashlib
import json
import sys

import numpy as np
import pandas as pd

keep, records_path, checker = sys.argv[1], sys.argv[2], sys.argv[3]
rec = json.load(open(records_path))
eyes = {e["eye"]: e for e in rec["eyes"]}


def md5(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


print("=== the bed of a state by several rules, mm (total / within 1.0 / within 1.5 by the middle) ===")
for eye in (6930, 6934, 6935):
    held = {}
    for s in "DAG":
        prefix = f"{keep}/{s}_e{eye}_f6"
        nodes = pd.read_parquet(prefix + "_nodes.parquet")
        seg = pd.read_parquet(prefix + "_segments.parquet")
        xyz = nodes[["x", "y", "depth"]].to_numpy()
        pa, pb = xyz[seg["a"].to_numpy()], xyz[seg["b"].to_numpy()]
        length = np.linalg.norm(pb - pa, axis=1)
        plane = np.linalg.norm(pb[:, :2] - pa[:, :2], axis=1)
        r = np.linalg.norm(0.5 * (pa[:, :2] + pb[:, :2]), axis=1)
        bed, kind, role = seg["bed"].to_numpy(), seg["kind"].to_numpy(), seg["role"].to_numpy()
        rules = {
            "bed 1, every piece": bed == 1,
            "bed 1, not a drawn vessel (role not 0)": (bed == 1) & (role != 0),
            "bed 1, capillaries (kind 3)": (bed == 1) & (kind == 3),
        }
        c = eyes[eye]["superficial_bed_by_state (c22_parts.py)"][s]
        print(f"eye {eye} state {s}: colleague total {c['mm_in_what_is_saved']} within 1.0 {c['mm_within_1mm (middle)']} within 1.5 {c['mm_within_1.5mm (middle)']}")
        for name, m in rules.items():
            print(f"     {name:40s} {length[m].sum():10.3f} / {length[m & (r < 1.0)].sum():8.3f} / {length[m & (r < 1.5)].sum():8.3f}"
                  f"   in the plane {plane[m].sum():10.3f} / {plane[m & (r < 1.0)].sum():8.3f}")
        roles_bed1 = pd.Series(length[bed == 1]).groupby(role[bed == 1]).sum().round(3).to_dict()
        print("     bed 1 by role, mm:", roles_bed1)
        m = (bed == 1) & (role != 0)
        held[s] = (length[m & (r < 1.0)].sum(), length[m & (r < 1.5)].sum(), length[m].sum(),
                   plane[m & (r < 1.0)].sum())
        for name in ("_nodes.parquet", "_segments.parquet", "_layers.npz"):
            mine = md5(prefix + name)
            theirs = eyes[eye]["builds"][s]["md5"]
            got = theirs.get(name) if isinstance(theirs, dict) else None
            print(f"     md5 {name}: {'the same as the build record' if got == mine else 'NOT the same: ' + str(got) + ' ' + mine}")
    print(f"eye {eye}: no matching, bed 1 without drawn vessels, D - A within 1.0: {held['D'][0] - held['A'][0]:.4f}  G - A: {held['G'][0] - held['A'][0]:.4f}"
          f" | within 1.5: D - A {held['D'][1] - held['A'][1]:.4f}  G - A {held['G'][1] - held['A'][1]:.4f}"
          f" | all: D - A {held['D'][2] - held['A'][2]:.4f}  G - A {held['G'][2] - held['A'][2]:.4f}"
          f" | in the plane within 1.0: D - A {held['D'][3] - held['A'][3]:.4f}  G - A {held['G'][3] - held['A'][3]:.4f}")

print()
print("=== the five eyes that were not built again: the colleague's rows beside the checker's records ===")
t = json.load(open(f"{checker}/take/e6802_f6.json"))
p = t["pairs"]["in G and not in A"]
print("structure of the checker's record, 'in G and not in A':")
for k, v in p.items():
    print("   ", k, ":", str(v)[:420])
print("   length_mm_in_what_is_saved G:", t["length_mm_in_what_is_saved"]["G"])
print()
for eye in (6802, 6804, 6929, 6931, 6932, 6930):
    t = json.load(open(f"{checker}/take/e{eye}_f6.json"))
    for pair, key in (("in G and not in A", "G_not_A"), ("in D and not in A", "D_not_A")):
        print(f"eye {eye} {key}: checker superficial = {str(t['pairs'][pair]['superficial'])[:300]}")
        c = eyes[eye][key]
        print(f"          colleague: total {c['total_mm']} within1 {c['within_1mm_mm']} within1.5 {c['within_1_5mm_mm']} nearest {c['nearest_mm']} parts {c['parts']} pieces {c['pieces']}")
    for s in "DAG":
        try:
            b = json.load(open(f"{checker}/build/{s}_e{eye}_f6.json"))
            same = b["md5"] == eyes[eye]["builds"][s]["md5"]
            print(f"          build {s}: md5 in the colleague's record the same as in the checker's: {same}; left standing in what is saved (checker's record): {b['wiring']['left_standing_on_no_way_in_what_is_saved']}")
        except Exception as err:  # the record is read, nothing is assumed about it
            print("          build", s, "not read:", repr(err)[:200])
