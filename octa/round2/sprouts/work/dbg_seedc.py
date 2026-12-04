import sys
import assemble as A
bed = sys.argv[1]
for L in (18.0, 24.0, 30.0):
    res = A.make(6001, (2.0, 0.0), 1.6, 0.4, params={"length": {bed: L}})
    st = res["meta"]["growth"][bed]
    print(bed, L, {k: st[k] for k in ("lattice_seeds", "sprouts", "second_wave_places", "fused", "unfused", "pieces_kept")}, round(st["length_mm"], 1), "ratio", round(st["length_mm"] / L, 2))
