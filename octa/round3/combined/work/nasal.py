"""nasal.py M.json [...] : the judge's nasal window (2 mm nasal): lengths and loops, the rows of the table"""
import json, sys
for f in sys.argv[1:]:
    m = json.load(open(f))["nasal"]
    L = [round(m["1mm"]["beds"][b]["capillaries_by_calibre_mm_per_mm2"], 1) for b in ("superficial", "intermediate", "deep")]
    lo = m["loops_1mm"]
    g = lambda *k: (lambda v: round(v, 2) if v < 10 else round(v))(__import__("functools").reduce(lambda d, kk: d[kk], k, lo))
    print(f.split("/")[-2][:8], f.split("/")[-1][:14], "L", L,
          "| loops w2w svp+drawn (own) / icp / dcp:", g("superficial", "with_drawn_vessels_wall_to_wall", "mean_um2"), f"({g('superficial', 'wall_to_wall', 'mean_um2')})", g("intermediate", "wall_to_wall", "mean_um2"), g("deep", "wall_to_wall", "mean_um2"),
          "| closed share svp+drawn / svp / icp / dcp:", g("superficial", "with_drawn_vessels_between_centrelines", "share_of_window_in_closed_loops"), g("superficial", "between_centrelines", "share_of_window_in_closed_loops"), g("intermediate", "between_centrelines", "share_of_window_in_closed_loops"), g("deep", "between_centrelines", "share_of_window_in_closed_loops"),
          "| loops/mm2 svp/icp/dcp", g("superficial", "with_drawn_vessels_wall_to_wall", "loops_per_mm2_of_window"), g("intermediate", "wall_to_wall", "loops_per_mm2_of_window"), g("deep", "wall_to_wall", "loops_per_mm2_of_window"),
          "| icp under 40000:", g("intermediate", "wall_to_wall", "mean_um2_of_meshes_under_40000um2"))
