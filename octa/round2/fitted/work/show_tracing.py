import json, sys
rows = [("skeleton mm/mm2", lambda s: s["plain"]["skeleton_mm_per_mm2"]["mean"]), ("vessel fraction", lambda s: s["plain"]["vessel_fraction"]["mean"]),
        ("loops/mm2", lambda s: s["plain"]["loops_per_mm2"]["mean"]), ("loop area mean", lambda s: s["plain"]["loop_area_um2"]["mean"]), ("loop area median", lambda s: s["plain"]["loop_area_um2"]["median"]),
        ("loop area CV", lambda s: s["plain"]["loop_area_um2"]["cv"]), ("elongation median", lambda s: s["plain"]["loop_elongation_400"]["median"]), ("share elong>2", lambda s: s["plain"]["loop_elongation_400"]["share_over_2"]),
        ("alignment", lambda s: s["plain"].get("loop_alignment", {}).get("mean", float("nan")) if isinstance(s["plain"].get("loop_alignment"), dict) else s.get("loop_alignment", {}).get("mean", float("nan"))),
        ("branch median um", lambda s: s["plain"]["thin_branch_length_um"]["median"]), ("tortuosity median", lambda s: s["plain"]["tortuosity_40"]["median"]), ("tortuosity p90", lambda s: s["plain"]["tortuosity_40"]["p90"]),
        ("4-way share", lambda s: s["plain"]["junction_degree"]["share_4_or_more"]), ("angle largest", lambda s: s["plain"]["angle_largest_deg"]["median"]), ("angle smallest", lambda s: s["plain"]["angle_smallest_deg"]["median"]),
        ("order 300um", lambda s: s["plain"]["order_windows"]["mean"]), ("density CV windows", lambda s: s["plain"]["density_windows_mm_per_mm2"]["cv"]), ("free ends/mm2", lambda s: s["plain"]["free_ends_per_mm2"]["mean"]),
        ("bg in loops", lambda s: s["plain"]["share_of_background_in_loops"]["mean"]),
        ("zone 0-60", lambda s: s["direction_to_zone"].get("0-60", {}).get("value", float("nan"))), ("zone 60-120", lambda s: s["direction_to_zone"].get("60-120", {}).get("value", float("nan"))),
        ("zone 120-200", lambda s: s["direction_to_zone"].get("120-200", {}).get("value", float("nan"))), ("zone 200-300", lambda s: s["direction_to_zone"].get("200-300", {}).get("value", float("nan"))),
        ("wide 0-40", lambda s: s["direction_to_wide_vessels"].get("0-40", {}).get("value", float("nan"))), ("wide 40-80", lambda s: s["direction_to_wide_vessels"].get("40-80", {}).get("value", float("nan"))),
        ("wide 80-140", lambda s: s["direction_to_wide_vessels"].get("80-140", {}).get("value", float("nan")))]
files = sys.argv[1:]
data = [json.load(open(f)) for f in files]
print(f"{'':22s}" + "".join(f"{f.split('/')[-1][:14]:>15s}" for f in files))
for name, get in rows:
    vals = []
    for d in data:
        try: vals.append(f"{get(d):15.3f}")
        except Exception as e: vals.append(f"{'-':>15s}")
    print(f"{name:22s}" + "".join(vals))
