"""How far does a missing halo reach? Build the 3 mm field with a smaller halo and compare with the 6 mm field."""
import sys, json
import assemble as A
sys.path.insert(0, "proto")
import same_tissue as ST
W = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/nets/"
seed = int(sys.argv[1])
ref = W + f"{seed}_f6"
if "--ref" in sys.argv:
    A.make(seed, (0.0, 0.0), 6.0, 0.4, prefix=ref)
for halo in [float(v) for v in sys.argv[2].split(",")]:
    A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=W + f"{seed}_h", halo=halo)
    out = ST.compare(W + f"{seed}_h", ref)
    print("halo", halo, {k: out[k] for k in ("pieces_compared", "without_partner", "other_radius", "other_kind", "large_field_pieces_missing_in_small")},
          "deepest", round(out.get("deepest_difference_mm_inside_the_saved_edge", 0.0), 3), out.get("differences_by_distance_inside_mm", {}), {b: v["without_partner"] for b, v in out["by_bed"].items()})
