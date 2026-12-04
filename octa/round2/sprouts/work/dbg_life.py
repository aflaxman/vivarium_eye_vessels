import sys
import assemble as A
for life in ((5, 14), (4, 10), (3, 8)):
    res = A.make(6001, (0.0, 0.0), 3.0, 0.4, params={"grow": {"svp": {"life": life}}})
    st = res["meta"]["growth"]
    seg = res["segments"]
    print(life, "svp left the plane", st["svp"]["left_the_plane"], "length", round(st["svp"]["length_mm"]), "| icp", st["icp"]["left_the_plane"], round(st["icp"]["length_mm"]), "| bridges kept (bed 4, role 8):", int(((seg["bed"] == 4) & (seg["role"] == 8)).sum()))
