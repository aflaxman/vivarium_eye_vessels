import json, sys
for path in sys.argv[1:]:
    d = json.load(open(path))["beds"]
    print(path)
    for bed in "0123":
        b = d[bed]
        f = lambda v, n=0: "-" if v is None else f"{v:.{n}f}"
        s, t = b["length_between_junctions_um"] or {}, b["length_over_chord"] or {}
        print(f"  bed {bed}: L {b['capillary_length_mm_per_mm2']:.1f} loops {b['loops']} area mean {f(b['loop_area_mean_um2'])} median {f(b['loop_area_median_um2'])} cv {f(b['loop_area_cv'],2)} elong {f(b['loop_elongation_median'],2)} "
              f"closed {b['share_of_window_in_closed_loops']:.2f} 4-way {f(b['junction_share_four_or_more'],2)} strand mean {f(s.get('mean'))} tort mean {f(t.get('mean'),3)} med {f(t.get('median'),3)} free {b['free_ends_per_mm2']:.0f}")
