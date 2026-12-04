import json, sys
files = sys.argv[1:]
data = [json.load(open(f)) for f in files]
rows = [("skeleton mm/mm2", lambda s: s["skeleton_mm_per_mm2"]["mean"]), ("skeleton sd between pictures", lambda s: s["skeleton_mm_per_mm2"]["sd"]), ("vessel fraction", lambda s: s["vessel_fraction"]["mean"]), ("loops/mm2", lambda s: s["loops_per_mm2"]["mean"]),
        ("loop area mean", lambda s: s["loop_area_um2"]["mean"]), ("loop area median", lambda s: s["loop_area_um2"]["median"]), ("loop area CV", lambda s: s["loop_area_um2"]["cv"]),
        ("elongation median", lambda s: s["loop_elongation_400"]["median"]), ("alignment", lambda s: s["loop_alignment"]["mean"]), ("branch median", lambda s: s["thin_branch_length_um"]["median"]),
        ("tortuosity median", lambda s: s["tortuosity_40"]["median"]), ("4-way share", lambda s: s["junction_degree"]["share_4_or_more"]), ("order 150um", lambda s: s["order_windows"]["mean"]),
        ("density CV 150um", lambda s: s["density_windows_mm_per_mm2"]["cv"]), ("free ends/mm2", lambda s: s["free_ends_per_mm2"]["mean"]), ("free-end share of length", lambda s: s["free_end_share_of_length"]["mean"]), ("bg in loops", lambda s: s["share_of_background_in_loops"]["mean"])]
for slab in ("superficial", "deep"):
    print(slab, f"{'':14s}" + "".join(f"{f.split('/')[-1][4:-5]:>12s}" for f in files))
    for name, get in rows:
        print(f"  {name:28s}" + "".join(f"{get(d[slab]):12.3f}" for d in data))
